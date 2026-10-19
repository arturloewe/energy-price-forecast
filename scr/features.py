import pandas as pd
import numpy as np

def create_market_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Residuallast und Erneuerbaren-Anteil
    ee_columns = [col for col in ['Wind Onshore', 'Wind Offshore', 'Solar'] if col in df.columns]
    df['total_renewable_generation_mw'] = df[ee_columns].sum(axis=1) if ee_columns else 0

    if 'load_forecast_mw' in df.columns:
        df['residual_load_mw'] = df['load_forecast_mw'] - df['total_renewable_generation_mw']
        df['renewable_share'] = np.where(
            df['load_forecast_mw'] > 0, 
            df['total_renewable_generation_mw'] / df['load_forecast_mw'], 
            0
        )

    # Kalendereffekte
    df['hour'] = df.index.hour
    df['dayofweek'] = df.index.dayofweek
    df['is_weekend'] = df['dayofweek'].isin([5, 6]).astype(int)
    df['is_peak_hour'] = ((df['hour'] >= 8) & (df['hour'] < 20) & (df['is_weekend'] == 0)).astype(int)

    # Preis-Lags und moving average
    if 'price_eur_mwh' in df.columns:
        df['price_lag_24h'] = df['price_eur_mwh'].shift(24)
        df['price_lag_168h'] = df['price_eur_mwh'].shift(168)
        df['price_rolling_mean_24h'] = df['price_eur_mwh'].shift(1).rolling(window=24).mean()

    return df.dropna()