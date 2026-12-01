import os
import pandas as pd
import requests
from dotenv import load_dotenv
from entsoe import EntsoePandasClient

load_dotenv()

def get_entsoe_data(start_date: pd.Timestamp, end_date: pd.Timestamp, country_code: str = 'DE_LU') -> pd.DataFrame:
    api_key = os.getenv('ENTSOE_API_KEY')
    if not api_key:
        raise ValueError('Kein ENTSOE_API_KEY gefunden!')
    
    client = EntsoePandasClient(api_key=api_key)
    prices = client.query_day_ahead_prices(country_code, start=start_date, end=end_date)
    df = pd.DataFrame(prices, columns=['price_eur_mwh'])
    
    try:
        df['load_forecast_mw'] = client.query_load_forecast(country_code, start=start_date, end=end_date)
    except Exception as e:
        print(f'Fehler bei Lastprognose: {e}')
        
    try:
        gen_forecast = client.query_wind_and_solar_forecast(country_code, start=start_date, end=end_date)
        df = df.join(gen_forecast)
    except Exception as e:
        print(f"Fehler bei Erzeugungsprognose: {e}")
        
    df.index.name = 'timestamp'
    return df

def get_open_meteo_data(lat: float, lon: float, start_date: pd.Timestamp, end_date: pd.Timestamp) -> pd.DataFrame:
    url = 'https://archive-api.open-meteo.com/v1/archive'
    params = {
        'latitude': lat,
        'longitude': lon,
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'hourly': ['wind_speed_100m', 'global_tilted_irradiance'],
        'timezone': 'Europe/Berlin'
    }
    response = requests.get(url, params=params)
    data = response.json()
    
    df_weather = pd.DataFrame(data['hourly'])
    # Um fehler bei Zeitumstellung zu vermeiden
    df_weather['time'] = pd.to_datetime(df_weather['time']).dt.tz_localize(
        'Europe/Berlin', ambiguous='NaT', nonexistent='shift_forward'
    )
    df_weather.set_index('time', inplace=True)
    return df_weather

def load_combined_raw_data(days_back: int = 90) -> pd.DataFrame:
    end = pd.Timestamp.now(tz='UTC').floor('D')
    start = end - pd.Timedelta(days=days_back)
    
    df = get_entsoe_data(start, end)
    # Wetterdaten für SH und Bayern
    df_wind = get_open_meteo_data(lat=54.3, lon=9.1, start_date=start, end_date=end)
    df_solar = get_open_meteo_data(lat=48.8, lon=11.5, start_date=start, end_date=end)
    
    df_wind.index = df_wind.index.tz_convert(df.index.tz)
    df_solar.index = df_solar.index.tz_convert(df.index.tz)
    
    wind_aligned = df_wind['wind_speed_100m'].reindex(df.index).interpolate(method='time')
    solar_aligned = df_solar['global_tilted_irradiance'].reindex(df.index).interpolate(method='time')

    df['wind_speed_100m_north'] = wind_aligned
    df['solar_irradiance_south'] = solar_aligned
    
    return df