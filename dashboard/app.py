import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
import joblib
import numpy as np

DB_PATH = 'data/supply_chain.db'

st.set_page_config(
    page_title="Supply Chain Analytics",
    page_icon="📦",
    layout="wide"
)

@st.cache_data
def load_table(table_name):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql(f'SELECT * FROM {table_name}', conn)
    conn.close()
    return df

def show_kpi(label, value, suffix=""):
    st.metric(label=label, value=f"{value}{suffix}")

# --- Sidebar ---
st.sidebar.title("📦 Supply Chain AI")
page = st.sidebar.radio("Navigate", [
    "Overview",
    "Inventory Monitor",
    "Demand Forecast",
    "Delay Risk",
    "Anomaly Detection",
    "Alerts"
])

# --- Overview Page ---
if page == "Overview":
    st.title("Supply Chain Analytics Dashboard")
    st.markdown("Real-time visibility into warehouse operations, demand, and logistics.")

    inventory = load_table('inventory')
    orders = load_table('orders')
    shipments = load_table('shipments')

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        show_kpi("Total Products", inventory['product'].nunique())
    with col2:
        show_kpi("Total Orders", len(orders))
    with col3:
        delay_pct = round(shipments['delayed'].mean() * 100, 1)
        show_kpi("Delay Rate", delay_pct, "%")
    with col4:
        low_stock = inventory[inventory['low_stock'] == 1]
        show_kpi("Low Stock Alerts", len(low_stock))

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Orders by Product")
        fig = px.bar(
            orders.groupby('product')['quantity'].sum().reset_index(),
            x='product', y='quantity', color='product',
            labels={'quantity': 'Total Quantity', 'product': 'Product'}
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Delay Rate by Route")
        fig = px.bar(
            shipments.groupby('route')['delayed'].mean().reset_index(),
            x='route', y='delayed', color='route',
            labels={'delayed': 'Delay Rate', 'route': 'Route'}
        )
        st.plotly_chart(fig, use_container_width=True)

# --- Inventory Monitor ---
elif page == "Inventory Monitor":
    st.title("Inventory Monitor")
    inventory = load_table('inventory')

    warehouse = st.selectbox("Select Warehouse", ["All"] + sorted(inventory['warehouse'].unique().tolist()))
    if warehouse != "All":
        inventory = inventory[inventory['warehouse'] == warehouse]

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Stock Levels by Product")
        fig = px.box(inventory, x='product', y='stock_level', color='product')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Low Stock Items")
        low = inventory[inventory['low_stock'] == 1][['product', 'warehouse', 'stock_level', 'reorder_point']]
        st.dataframe(low, use_container_width=True)

    st.subheader("Full Inventory Table")
    st.dataframe(inventory, use_container_width=True)

# --- Demand Forecast ---
elif page == "Demand Forecast":
    st.title("Demand Forecast")
    demand = load_table('demand')

    product = st.selectbox("Select Product", sorted(demand['product'].unique().tolist()))
    filtered = demand[demand['product'] == product]

    st.subheader(f"Demand trend — {product}")
    fig = px.line(
        filtered.groupby('date')['demand'].mean().reset_index(),
        x='date', y='demand',
        labels={'demand': 'Avg Demand', 'date': 'Date'}
    )
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Demand by Warehouse")
        fig = px.bar(
            filtered.groupby('warehouse')['demand'].mean().reset_index(),
            x='warehouse', y='demand', color='warehouse'
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Demand by Month")
        fig = px.line(
            filtered.groupby('month')['demand'].mean().reset_index(),
            x='month', y='demand', markers=True
        )
        st.plotly_chart(fig, use_container_width=True)

# --- Delay Risk ---
elif page == "Delay Risk":
    st.title("Delivery Delay Risk")
    shipments = load_table('shipments')

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Delay Rate by Supplier")
        fig = px.bar(
            shipments.groupby('supplier')['delayed'].mean().reset_index(),
            x='supplier', y='delayed', color='supplier',
            labels={'delayed': 'Delay Rate'}
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Delay Days Distribution")
        fig = px.histogram(shipments, x='delay_days', nbins=20, color_discrete_sequence=['#EF553B'])
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Shipments with High Delay Risk")
    high_risk = shipments[shipments['delayed'] == 1][
        ['shipment_id', 'route', 'supplier', 'product', 'delay_days', 'vehicle_load_pct']
    ].sort_values('delay_days', ascending=False)
    st.dataframe(high_risk, use_container_width=True)

# --- Anomaly Detection ---
elif page == "Anomaly Detection":
    st.title("Anomaly Detection")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Inventory Anomalies")
        inv = load_table('inventory_anomalies')
        anomalies = inv[inv['is_anomaly'] == 1][['product', 'warehouse', 'stock_level', 'unit_price']]
        st.dataframe(anomalies, use_container_width=True)

        fig = px.scatter(inv, x='stock_level', y='unit_price',
                        color=inv['is_anomaly'].map({0: 'Normal', 1: 'Anomaly'}),
                        color_discrete_map={'Normal': '#00CC96', 'Anomaly': '#EF553B'},
                        title="Stock Level vs Unit Price")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Order Anomalies")
        ord_df = load_table('order_anomalies')
        anomalies_ord = ord_df[ord_df['is_anomaly'] == 1][['order_id', 'product', 'quantity', 'total_value']]
        st.dataframe(anomalies_ord, use_container_width=True)

        fig = px.scatter(ord_df, x='quantity', y='total_value',
                        color=ord_df['is_anomaly'].map({0: 'Normal', 1: 'Anomaly'}),
                        color_discrete_map={'Normal': '#00CC96', 'Anomaly': '#EF553B'},
                        title="Quantity vs Total Value")
        st.plotly_chart(fig, use_container_width=True)

# --- Alerts ---
elif page == "Alerts":
    st.title("Alerts & Notifications")

    inventory = load_table('inventory')
    shipments = load_table('shipments')

    st.subheader("🔴 Low Stock Alerts")
    low_stock = inventory[inventory['low_stock'] == 1][
        ['product', 'warehouse', 'stock_level', 'reorder_point']
    ].sort_values('stock_level')
    if len(low_stock) > 0:
        st.error(f"{len(low_stock)} products are below reorder point!")
        st.dataframe(low_stock, use_container_width=True)
    else:
        st.success("All stock levels are healthy.")

    st.subheader("🟡 Delayed Shipments")
    delayed = shipments[shipments['delayed'] == 1][
        ['shipment_id', 'route', 'supplier', 'delay_days']
    ].sort_values('delay_days', ascending=False)
    if len(delayed) > 0:
        st.warning(f"{len(delayed)} shipments are delayed!")
        st.dataframe(delayed, use_container_width=True)
    else:
        st.success("All shipments are on time.")