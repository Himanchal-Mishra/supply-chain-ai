import pandas as pd
import numpy as np
import sqlite3
import joblib
import os
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder

DB_PATH = 'data/supply_chain.db'

def load_data():
    conn = sqlite3.connect(DB_PATH)
    inventory = pd.read_sql('SELECT * FROM inventory', conn)
    orders = pd.read_sql('SELECT * FROM orders', conn)
    conn.close()
    return inventory, orders

def detect_inventory_anomalies(df):
    features = ['stock_level', 'reorder_point', 'unit_price']
    X = df[features]

    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42
    )
    df = df.copy()
    df['anomaly_score'] = model.fit_predict(X)
    df['is_anomaly'] = (df['anomaly_score'] == -1).astype(int)

    anomaly_count = df['is_anomaly'].sum()
    print(f"Inventory anomalies detected : {anomaly_count} out of {len(df)} records")
    return model, df

def detect_order_anomalies(df):
    features = ['quantity', 'unit_price', 'total_value']
    X = df[features]

    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42
    )
    df = df.copy()
    df['anomaly_score'] = model.fit_predict(X)
    df['is_anomaly'] = (df['anomaly_score'] == -1).astype(int)

    anomaly_count = df['is_anomaly'].sum()
    print(f"Order anomalies detected     : {anomaly_count} out of {len(df)} records")
    return model, df

def save_anomaly_results(inventory_df, orders_df):
    conn = sqlite3.connect(DB_PATH)
    inventory_df.to_sql('inventory_anomalies', conn, if_exists='replace', index=False)
    orders_df.to_sql('order_anomalies', conn, if_exists='replace', index=False)
    conn.close()
    print("Anomaly results saved to database")

if __name__ == '__main__':
    os.makedirs('models/saved', exist_ok=True)

    print("Loading data...")
    inventory, orders = load_data()

    print("Running anomaly detection...")
    inv_model, inventory_with_anomalies = detect_inventory_anomalies(inventory)
    ord_model, orders_with_anomalies = detect_order_anomalies(orders)

    print("Saving models and results...")
    joblib.dump(inv_model, 'models/saved/anomaly_inventory.pkl')
    joblib.dump(ord_model, 'models/saved/anomaly_orders.pkl')

    save_anomaly_results(inventory_with_anomalies, orders_with_anomalies)

    print("\nSample anomalous inventory records:")
    print(inventory_with_anomalies[inventory_with_anomalies['is_anomaly'] == 1][
        ['product', 'warehouse', 'stock_level', 'unit_price']
    ].head())

    print("\nDone!")