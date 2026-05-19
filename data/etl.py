import pandas as pd
import sqlite3
import os

DB_PATH = 'data/supply_chain.db'

def load_raw_data():
    inventory = pd.read_csv('data/raw/inventory.csv', parse_dates=['date'])
    orders = pd.read_csv('data/raw/orders.csv', parse_dates=['order_date'])
    shipments = pd.read_csv('data/raw/shipments.csv', parse_dates=['dispatch_date'])
    demand = pd.read_csv('data/raw/demand.csv', parse_dates=['date'])
    return inventory, orders, shipments, demand

def clean_inventory(df):
    df = df.drop_duplicates()
    df = df.dropna()
    df['low_stock'] = (df['stock_level'] < df['reorder_point']).astype(int)
    return df

def clean_orders(df):
    df = df.drop_duplicates(subset=['order_id'])
    df = df.dropna()
    df['order_month'] = df['order_date'].dt.month
    df['order_dayofweek'] = df['order_date'].dt.dayofweek
    return df

def clean_shipments(df):
    df = df.drop_duplicates(subset=['shipment_id'])
    df = df.dropna()
    df['delay_days'] = df['actual_days'] - df['expected_days']
    df['delay_days'] = df['delay_days'].clip(lower=0)
    return df

def clean_demand(df):
    df = df.drop_duplicates()
    df = df.dropna()
    df = df.sort_values(['product', 'warehouse', 'date'])
    df['demand_lag1'] = df.groupby(['product', 'warehouse'])['demand'].shift(1)
    df['demand_rolling7'] = df.groupby(['product', 'warehouse'])['demand'].transform(
        lambda x: x.rolling(7, min_periods=1).mean()
    )
    df = df.dropna()
    return df

def save_to_db(inventory, orders, shipments, demand):
    conn = sqlite3.connect(DB_PATH)
    inventory.to_sql('inventory', conn, if_exists='replace', index=False)
    orders.to_sql('orders', conn, if_exists='replace', index=False)
    shipments.to_sql('shipments', conn, if_exists='replace', index=False)
    demand.to_sql('demand', conn, if_exists='replace', index=False)
    conn.close()
    print(f"All tables saved to {DB_PATH}")

if __name__ == '__main__':
    print("Loading raw data...")
    inventory, orders, shipments, demand = load_raw_data()

    print("Cleaning data...")
    inventory = clean_inventory(inventory)
    orders = clean_orders(orders)
    shipments = clean_shipments(shipments)
    demand = clean_demand(demand)

    print("Saving to database...")
    save_to_db(inventory, orders, shipments, demand)

    print(f"Inventory: {len(inventory)} rows")
    print(f"Orders: {len(orders)} rows")
    print(f"Shipments: {len(shipments)} rows")
    print(f"Demand: {len(demand)} rows")
    print("ETL complete!")