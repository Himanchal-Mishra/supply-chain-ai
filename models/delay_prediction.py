import pandas as pd
import numpy as np
import sqlite3
import joblib
import os
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder

DB_PATH = 'data/supply_chain.db'

def load_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql('SELECT * FROM shipments', conn)
    conn.close()
    return df

def prepare_features(df):
    le_route = LabelEncoder()
    le_supplier = LabelEncoder()
    le_product = LabelEncoder()

    df['route_enc'] = le_route.fit_transform(df['route'])
    df['supplier_enc'] = le_supplier.fit_transform(df['supplier'])
    df['product_enc'] = le_product.fit_transform(df['product'])

    features = ['route_enc', 'supplier_enc', 'product_enc',
                'quantity', 'expected_days', 'distance_km', 'vehicle_load_pct']
    target = 'delayed'

    return df[features], df[target], le_route, le_supplier, le_product

def train_model(X, y):
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = XGBClassifier(
        n_estimators=100,
        max_depth=4,
        learning_rate=0.1,
        random_state=42,
        eval_metric='logloss'
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)

    print(f"Accuracy : {acc * 100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['On Time', 'Delayed']))

    return model, X_test, y_test, y_pred

if __name__ == '__main__':
    os.makedirs('models/saved', exist_ok=True)

    print("Loading data...")
    df = load_data()

    print("Preparing features...")
    X, y, le_route, le_supplier, le_product = prepare_features(df)

    print("Training delay prediction model...")
    model, X_test, y_test, y_pred = train_model(X, y)

    print("\nSaving model...")
    joblib.dump(model, 'models/saved/delay_prediction.pkl')
    joblib.dump(le_route, 'models/saved/le_route.pkl')
    joblib.dump(le_supplier, 'models/saved/le_supplier.pkl')
    joblib.dump(le_product, 'models/saved/le_product_delay.pkl')

    print("Model saved to models/saved/")
    print("Done!")
    