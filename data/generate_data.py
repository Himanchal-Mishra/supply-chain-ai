import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta
import os

fake = Faker()
random.seed(42)
np.random.seed(42)

PRODUCTS = ['Laptop', 'Monitor', 'Keyboard', 'Mouse', 'Headphones',
            'Webcam', 'Desk Chair', 'USB Hub', 'Printer', 'Scanner']

SUPPLIERS = ['TechSupply Co', 'GlobalParts Ltd', 'FastShip Inc',
             'ReliSource', 'PrimeParts']

WAREHOUSES = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Hyderabad']

ROUTES = ['Mumbai-Delhi', 'Delhi-Bangalore', 'Mumbai-Chennai',
          'Bangalore-Hyderabad', 'Chennai-Delhi']

def generate_inventory(n=500):
    records = []
    for _ in range(n):
        product = random.choice(PRODUCTS)
        records.append({
            'date': fake.date_between(start_date='-1y', end_date='today'),
            'product': product,
            'warehouse': random.choice(WAREHOUSES),
            'stock_level': random.randint(0, 500),
            'reorder_point': random.randint(20, 80),
            'unit_price': round(random.uniform(10, 1500), 2)
        })
    return pd.DataFrame(records)

def generate_orders(n=1000):
    records = []
    for _ in range(n):
        order_date = fake.date_between(start_date='-1y', end_date='today')
        quantity = random.randint(1, 50)
        records.append({
            'order_id': fake.uuid4()[:8].upper(),
            'order_date': order_date,
            'product': random.choice(PRODUCTS),
            'supplier': random.choice(SUPPLIERS),
            'warehouse': random.choice(WAREHOUSES),
            'quantity': quantity,
            'unit_price': round(random.uniform(10, 1500), 2),
        })
    df = pd.DataFrame(records)
    df['total_value'] = df['quantity'] * df['unit_price']
    return df

def generate_shipments(n=800):
    records = []
    for _ in range(n):
        dispatch_date = fake.date_between(start_date='-1y', end_date='today')
        expected_days = random.randint(2, 7)
        actual_days = expected_days + random.choice([-1, 0, 0, 1, 2, 3, 5])
        actual_days = max(1, actual_days)
        delayed = 1 if actual_days > expected_days else 0
        records.append({
            'shipment_id': fake.uuid4()[:8].upper(),
            'dispatch_date': dispatch_date,
            'route': random.choice(ROUTES),
            'supplier': random.choice(SUPPLIERS),
            'product': random.choice(PRODUCTS),
            'quantity': random.randint(1, 100),
            'expected_days': expected_days,
            'actual_days': actual_days,
            'delayed': delayed,
            'distance_km': random.randint(200, 2000),
            'vehicle_load_pct': round(random.uniform(40, 100), 1)
        })
    return pd.DataFrame(records)

def generate_demand(n=1000):
    records = []
    for _ in range(n):
        date = fake.date_between(start_date='-1y', end_date='today')
        product = random.choice(PRODUCTS)
        base_demand = random.randint(10, 200)
        seasonal_factor = 1 + 0.3 * np.sin(2 * np.pi * date.month / 12)
        demand = int(base_demand * seasonal_factor + random.randint(-10, 10))
        records.append({
            'date': date,
            'product': product,
            'warehouse': random.choice(WAREHOUSES),
            'demand': max(0, demand),
            'month': date.month,
            'day_of_week': date.weekday(),
            'is_weekend': 1 if date.weekday() >= 5 else 0
        })
    return pd.DataFrame(records)

if __name__ == '__main__':
    os.makedirs('data/raw', exist_ok=True)

    print("Generating inventory data...")
    generate_inventory().to_csv('data/raw/inventory.csv', index=False)

    print("Generating orders data...")
    generate_orders().to_csv('data/raw/orders.csv', index=False)

    print("Generating shipments data...")
    generate_shipments().to_csv('data/raw/shipments.csv', index=False)

    print("Generating demand data...")
    generate_demand().to_csv('data/raw/demand.csv', index=False)

    print("Done! All files saved to data/raw/")