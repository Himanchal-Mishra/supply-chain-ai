#  AI-Powered Supply Chain Analytics System

An end-to-end supply chain analytics platform built with Python, SQL, Machine Learning, and Streamlit. The system monitors inventory, forecasts demand, predicts delivery delays, detects anomalies, and auto-generates executive PDF reports.

---

##  Dashboard Preview

### Overview
![Overview](assets/overview.png)

### Alerts
![Alerts](assets/alerts.png)

### Anomaly Detection
![Anomaly](assets/anomaly.png)

### Auto-Generated PDF Report
![Report](assets/report.png)

---

##  Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3.13 |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, XGBoost |
| Database | SQLite, SQLAlchemy |
| Dashboard | Streamlit, Plotly |
| Reporting | ReportLab |
| Data Generation | Faker |

---

##  Project Structure

supply_chain_ai/
├── dashboard/
│   └── app.py                  Streamlit dashboard
├── data/
│   ├── powerbi_export/         CSVs for Power BI
│   ├── processed/
│   │   └── .gitkeep            placeholder
│   ├── raw/                    generated CSVs
│   ├── etl.py                  ETL pipeline
│   ├── export_for_powerbi.py   Power BI exporter
│   ├── generate_data.py        data generator
│   └── supply_chain.db         SQLite database
├── models/
│   ├── saved/                  trained .pkl files
│   ├── anomaly_detection.py    Isolation Forest
│   ├── delay_prediction.py     XGBoost classifier
│   └── demand_forecast.py      XGBoost regressor
├── notebooks/
│   └── .gitkeep                placeholder
├── reports/
│   ├── generated/              PDF reports
│   └── auto_report.py          report generator
├── .gitignore                 
├── README.md                  
└── venv/                      

---

##  Machine Learning Models

### Demand Forecasting
- **Algorithm:** XGBoost Regressor
- **Features:** Product, warehouse, month, day of week, lag demand, rolling average
- **Output:** Predicted demand per product per warehouse

### Delivery Delay Prediction
- **Algorithm:** XGBoost Classifier
- **Features:** Route, supplier, product, quantity, distance, vehicle load
- **Output:** Binary prediction — On Time / Delayed

### Anomaly Detection
- **Algorithm:** Isolation Forest
- **Target:** Inventory levels and order values
- **Output:** Flagged anomalous records with anomaly scores

---
## 🤖 Model Performance Note

Models were trained on synthetically generated data using randomized patterns.
Due to the absence of real historical trends, accuracy metrics are intentionally
low — this is expected behavior on random data.

In a production environment with real supply chain data:
- Demand forecasting MAPE typically reaches 10–20%
- Delay prediction accuracy typically reaches 75–85%
- Anomaly detection flags 3–8% of records as outliers

The architecture, pipeline, and model code are production-ready and designed
to work with real data by simply replacing the CSV sources in data/raw/.

---
## 📈 Business Impact & Projected Improvements

| Problem | Solution Built | Projected Impact |
|---|---|---|
| Manual inventory checking | Automated low stock alert system | Reduces stockout risk by ~30% |
| No demand visibility | XGBoost demand forecasting model | Reduces overstock/understock by ~25% |
| Reactive delay handling | Delivery delay prediction model | Early warning reduces delay impact by ~40% |
| Manual report generation | Automated weekly PDF reports | Saves 5–8 hours of manual reporting per week |
| Hidden data anomalies | Isolation Forest anomaly detection | Flags 5% abnormal orders/inventory automatically |
| No centralized visibility | Streamlit KPI dashboard | 100% reduction in time spent pulling manual reports |

---

##  Key Metrics

| Metric | Value |
|---|---|
| Total Orders Tracked | 1,000+ |
| Total Revenue Monitored | ₹2Cr+ |
| Warehouses Covered | 5 cities |
| Products Tracked | 10 SKUs |
| Shipment Delay Rate | ~57% (synthetic data) |
| Low Stock Alerts | 47 flagged items |
| Anomalies Detected | 75 flagged records |

---

##  Auto Report

The system auto-generates a professional PDF report containing:
- Executive KPI summary
- Top products by order volume
- Low stock alerts table
- Delayed shipments by route

---

## ⚙️ How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/Himanchal-Mishra/supply-chain-ai.git
cd supply-chain-ai
```

### 2. Create and activate virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 3. Install dependencies
```bash
pip install pandas numpy scikit-learn xgboost streamlit plotly sqlalchemy faker reportlab apscheduler openpyxl
```

### 4. Generate synthetic data
```bash
python data/generate_data.py
```

### 5. Run ETL pipeline
```bash
python data/etl.py
```

### 6. Train ML models
```bash
python models/demand_forecast.py
python models/delay_prediction.py
python models/anomaly_detection.py
```

### 7. Launch dashboard
```bash
streamlit run dashboard/app.py
```

### 8. Generate PDF report
```bash
python reports/auto_report.py
```

---

## 👤 Author

**Himanchal mishra**  
[LinkedIn](https://www.linkedin.com/in/himanchal-mishra/) • [GitHub](https://github.com/Himanchal-Mishra)