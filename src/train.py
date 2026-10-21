import numpy as np
import xgboost as xgb
from sklearn.metrics import mean_absolute_error, mean_squared_error
from .data_loader import load_combined_raw_data
from .features import create_market_features

def train_day_ahead_model(days_back: int = 90):
    print('Lade Rohdaten.')
    df_raw = load_combined_raw_data(days_back=days_back)
    
    print('Erstelle Features.')
    df = create_market_features(df_raw)
    
    target = 'price_eur_mwh'
    ignore_cols = [target, 'timestamp']
    features = [col for col in df.columns if col not in ignore_cols]
    
    split_idx = int(len(df) * 0.8)
    train_df = df.iloc[:split_idx]
    test_df = df.iloc[split_idx:]
    
    X_train, y_train = train_df[features], train_df[target]
    X_test, y_test = test_df[features], test_df[target]
    
    print(f'Trainingsdaten: {len(X_train)} Stunden, Testdaten: {len(X_test)} Stunden')
    
    model = xgb.XGBRegressor(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=6,
        random_state=42
    )
    
    model.fit(X_train, y_train)
    
    predictions = model.predict(X_test)
    
    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    
    naive_mae = mean_absolute_error(y_test, X_test['price_lag_24h'])
    
    print('Ergebnisse:')
    print(f'XGBoost MAE:       {mae:.2f} €/MWh')
    print(f'XGBoost RMSE:      {rmse:.2f} €/MWh')
    print(f'Naive Baseline MAE:{naive_mae:.2f} €/MWh')
    
    return model, test_df, predictions

if __name__ == '__main__':
    train_day_ahead_model(days_back=90)