import pandas as pd
import sqlite3

def generate_simple_dashboard():
    conn = sqlite3.connect('hotel.db')
    
    # ดึงข้อมูลสรุป
    df_cust = pd.read_sql_query("SELECT count(*) as total FROM customers", conn)
    df_rooms = pd.read_sql_query("SELECT count(*) as total FROM rooms", conn)
    df_trans = pd.read_sql_query("SELECT sum(amount) as total FROM transactions WHERE category='Income'", conn)
    
    # สร้าง HTML แบบง่ายๆ
    html_content = f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Hotel ERP Dashboard</title>
        <style>
            body {{ font-family: sans-serif; padding: 20px; background: #f0f2f5; }}
            .card {{ background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); margin-bottom: 20px; }}
            h1 {{ color: #1a73e8; }}
            .stat {{ font-size: 24px; font-weight: bold; color: #333; }}
            table {{ width: 100%; border-collapse: collapse; background: white; }}
            th, td {{ padding: 12px; border: 1px solid #ddd; text-align: left; }}
            th {{ background: #1a73e8; color: white; }}
        </style>
    </head>
    <body>
        <h1>📊 ระบบบริหารโรงแรม (ERP Dashboard)</h1>
        <div style="display: flex; gap: 20px;">
            <div class="card">
                <div>ลูกค้าทั้งหมด</div>
                <div class="stat">{df_cust['total'][0]} คน</div>
            </div>
            <div class="card">
                <div>ห้องพักทั้งหมด</div>
                <div class="stat">{df_rooms['total'][0]} ห้อง</div>
            </div>
            <div class="card">
                <div>รายได้รวม</div>
                <div class="stat">{df_trans['total'][0] or 0:,.2f} บาท</div>
            </div>
        </div>
        
        <div class="card">
            <h2>รายชื่อลูกค้าล่าสุด (ติด Tag เรียบร้อย)</h2>
            {pd.read_sql_query("SELECT 'CUST-'||printf('%05d', id) as ID, name, phone, customer_type FROM customers LIMIT 10", conn).to_html(index=False, classes='table')}
        </div>
    </body>
    </html>
    """
    
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
    print("✅ Dashboard generated as index.html")

if __name__ == "__main__":
    generate_simple_dashboard()
