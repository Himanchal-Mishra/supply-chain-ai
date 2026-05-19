import pandas as pd
import numpy as np
import sqlite3
import joblib
import os
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error
from sklearn.preprocessing import LabelEncoder

DB_PATH = 'data/supply_chain.db'

def load_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql('SELECT * FROM demand', conn)
    conn.close()
    return df

def prepare_features(df):
    le_product = LabelEncoder()
    le_warehouse = LabelEncoder()
    df['product_enc'] = le_product.fit_transform(df['product'])
    df['warehouse_enc'] = le_warehouse.fit_transform(df['warehouse'])

    features = ['product_enc', 'warehouse_enc', 'month',
                'day_of_week', 'is_weekend', 'demand_lag1', 'demand_rolling7']
    target = 'demand'

    return df[features], df[target], le_product, le_warehouse

def train_model(X, y):
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    model = XGBRegressor(
        n_estimators=100,
        max_depth=4,
        learning_rate=0.1,
        random_state=42
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    mape = mean_absolute_percentage_error(y_test, y_pred) * 100

    print(f"MAE  : {mae:.2f}")
    print(f"MAPE : {mape:.2f}%")
    print(f"Forecast accuracy : {100 - mape:.2f}%")

    return model, X_test, y_test, y_pred

if __name__ == '__main__':
    os.makedirs('models/saved', exist_ok=True)

    print("Loading data...")
    df = load_data()

    print("Preparing features...")
    X, y, le_product, le_warehouse = prepare_features(df)

    print("Training demand forecast model...")
    model, X_test, y_test, y_pred = train_model(X, y)

    print("Saving model...")
    joblib.dump(model, 'models/saved/demand_forecast.pkl')
    joblib.dump(le_product, 'models/saved/le_product.pkl')
    joblib.dump(le_warehouse, 'models/saved/le_warehouse.pkl')

    print("Model saved to models/saved/")
    print("Done!")