import sqlite3
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from datetime import datetime
import os

DB_PATH = 'data/supply_chain.db'
REPORT_DIR = 'reports/generated'

def load_data():
    conn = sqlite3.connect(DB_PATH)
    inventory = pd.read_sql('SELECT * FROM inventory', conn)
    orders = pd.read_sql('SELECT * FROM orders', conn)
    shipments = pd.read_sql('SELECT * FROM shipments', conn)
    conn.close()
    return inventory, orders, shipments

def generate_report():
    os.makedirs(REPORT_DIR, exist_ok=True)
    today = datetime.now().strftime('%Y-%m-%d')
    filename = f"{REPORT_DIR}/supply_chain_report_{today}.pdf"

    inventory, orders, shipments = load_data()

    doc = SimpleDocTemplate(filename, pagesize=A4,
                            rightMargin=0.75*inch, leftMargin=0.75*inch,
                            topMargin=0.75*inch, bottomMargin=0.75*inch)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('title', fontSize=20, fontName='Helvetica-Bold',
                                  spaceAfter=6, textColor=colors.HexColor('#1a1a2e'))
    heading_style = ParagraphStyle('heading', fontSize=13, fontName='Helvetica-Bold',
                                    spaceAfter=4, spaceBefore=12,
                                    textColor=colors.HexColor('#16213e'))
    normal_style = styles['Normal']

    elements = []

    # Title
    elements.append(Paragraph("Supply Chain Analytics Report", title_style))
    elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%d %B %Y, %H:%M')}", normal_style))
    elements.append(Spacer(1, 0.2*inch))

    # KPI Summary
    elements.append(Paragraph("Executive Summary", heading_style))
    total_orders = len(orders)
    total_revenue = round(orders['total_value'].sum(), 2)
    delay_rate = round(shipments['delayed'].mean() * 100, 1)
    low_stock_count = len(inventory[inventory['low_stock'] == 1])

    kpi_data = [
        ['Metric', 'Value'],
        ['Total Orders', str(total_orders)],
        ['Total Revenue (INR)', f"₹{total_revenue:,.2f}"],
        ['Shipment Delay Rate', f"{delay_rate}%"],
        ['Low Stock Alerts', str(low_stock_count)],
        ['Warehouses Active', str(inventory['warehouse'].nunique())],
        ['Products Tracked', str(inventory['product'].nunique())],
    ]

    kpi_table = Table(kpi_data, colWidths=[3*inch, 3*inch])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#16213e')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 11),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#f5f5f5'), colors.white]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(kpi_table)
    elements.append(Spacer(1, 0.2*inch))

    # Top Products by Order Volume
    elements.append(Paragraph("Top Products by Order Volume", heading_style))
    top_products = orders.groupby('product')['quantity'].sum().sort_values(ascending=False).head(5).reset_index()
    top_products.columns = ['Product', 'Total Quantity']

    prod_data = [list(top_products.columns)] + top_products.values.tolist()
    prod_table = Table(prod_data, colWidths=[3*inch, 3*inch])
    prod_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0f3460')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 11),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#f5f5f5'), colors.white]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(prod_table)
    elements.append(Spacer(1, 0.2*inch))

    # Low Stock Alerts
    elements.append(Paragraph("Low Stock Alerts", heading_style))
    low_stock = inventory[inventory['low_stock'] == 1][
        ['product', 'warehouse', 'stock_level', 'reorder_point']
    ].sort_values('stock_level').head(10)
    low_stock.columns = ['Product', 'Warehouse', 'Stock Level', 'Reorder Point']

    ls_data = [list(low_stock.columns)] + low_stock.values.tolist()
    ls_table = Table(ls_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    ls_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e94560')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#fff0f0'), colors.white]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('PADDING', (0,0), (-1,-1), 7),
    ]))
    elements.append(ls_table)
    elements.append(Spacer(1, 0.2*inch))

    # Delayed Shipments Summary
    elements.append(Paragraph("Delayed Shipments Summary", heading_style))
    delayed = shipments[shipments['delayed'] == 1].groupby('route')['delayed'].count().reset_index()
    delayed.columns = ['Route', 'Delayed Count']
    delayed = delayed.sort_values('Delayed Count', ascending=False)

    del_data = [list(delayed.columns)] + delayed.values.tolist()
    del_table = Table(del_data, colWidths=[3*inch, 3*inch])
    del_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f5a623')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 11),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#fffbf0'), colors.white]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(del_table)

    doc.build(elements)
    print(f"Report saved to: {filename}")
    return filename

if __name__ == '__main__':
    print("Generating supply chain report...")
    generate_report()
    print("Done!")