import sqlite3
import pandas as pd
import os

DB_PATH = 'data/supply_chain.db'
EXPORT_DIR = 'data/powerbi_export'

os.makedirs(EXPORT_DIR, exist_ok=True)

conn = sqlite3.connect(DB_PATH)

tables = ['inventory', 'orders', 'shipments', 'demand',
          'inventory_anomalies', 'order_anomalies']

for table in tables:
    df = pd.read_sql(f'SELECT * FROM {table}', conn)
    path = f'{EXPORT_DIR}/{table}.csv'
    df.to_csv(path, index=False)
    print(f"Exported {table} — {len(df)} rows → {path}")

conn.close()
print("All tables exported for Power BI!")