import sqlite3
import pandas as pd

DB_PATH = 'hotel_system/backend/hotel.db'
CONFIG_DIR = 'hotel_system/MASTER_DATA_CONFIG'

def setup_master_config():
    conn = sqlite3.connect(DB_PATH)
    
    # ==========================================
    # 1. MASTER ASSETS (ทรัพย์สิน: ห้องพัก/บ้านพัก)
    # ==========================================
    print("Generating Master Assets (Rooms/Houses)...")
    # สมมติ Logic: ถ้าเลขห้องขึ้นต้นด้วย 'H' หรือ 'V' ให้ถือว่าเป็นบ้าน (House/Villa) นอกนั้นเป็นห้อง (Room)
    # และดึงราคากลางออกมา
    df_assets = pd.read_sql_query("""
        SELECT 
            'ASSET-' || room_number as Asset_ID,
            CASE 
                WHEN room_number LIKE 'H%' OR room_number LIKE 'V%' OR room_number LIKE 'บ้าน%' THEN 'House'
                ELSE 'Room' 
            END as Asset_Type,
            room_number as Asset_Name,
            price_daily as Std_Daily_Price,
            price_monthly as Std_Monthly_Price,
            status as Current_Condition -- (Available/Maintenance) สถานะทางกายภาพ
        FROM rooms
        ORDER BY Asset_Type, Asset_Name
    """, conn)
    df_assets.to_csv(f'{CONFIG_DIR}/MASTER_ASSETS.csv', index=False, encoding='utf-8-sig')

    # ==========================================
    # 2. MASTER CUSTOMERS (ทะเบียนลูกค้า)
    # ==========================================
    print("Generating Master Customers...")
    df_customers = pd.read_sql_query("""
        SELECT 
            'CUST-' || printf('%05d', id) as Customer_ID,
            name as Full_Name,
            phone as Mobile_No,
            id_card as National_ID,
            address as Permanent_Address,
            customer_type as Default_Tier -- Regular/VIP (มีผลต่อส่วนลด)
        FROM customers
    """, conn)
    df_customers.to_csv(f'{CONFIG_DIR}/MASTER_CUSTOMERS.csv', index=False, encoding='utf-8-sig')

    # ==========================================
    # 3. MASTER SERVICES (บัญชีค่าบริการกลาง)
    # ==========================================
    print("Generating Service Catalog...")
    # สร้างข้อมูลจำลองสำหรับ Config ราคากลาง (เนื่องจากใน DB เก่ายังไม่มี Table นี้)
    service_data = [
        {'Service_Code': 'SVC-ELEC', 'Name': 'ค่าไฟฟ้า (Electricity)', 'Unit_Price': 7.00, 'Unit_Type': 'Per Unit'},
        {'Service_Code': 'SVC-WATER', 'Name': 'ค่าน้ำประปา (Water)', 'Unit_Price': 18.00, 'Unit_Type': 'Per Unit'},
        {'Service_Code': 'SVC-CLEAN', 'Name': 'ค่าทำความสะอาด (Cleaning)', 'Unit_Price': 300.00, 'Unit_Type': 'Per Time'},
        {'Service_Code': 'SVC-WIFI', 'Name': 'อินเทอร์เน็ตรายเดือน (WiFi)', 'Unit_Price': 200.00, 'Unit_Type': 'Per Month'},
        {'Service_Code': 'SVC-KEY', 'Name': 'ค่าปรับกุญแจหาย (Lost Key)', 'Unit_Price': 500.00, 'Unit_Type': 'Per Item'},
    ]
    df_services = pd.DataFrame(service_data)
    df_services.to_csv(f'{CONFIG_DIR}/MASTER_SERVICES.csv', index=False, encoding='utf-8-sig')

    print(f"\nConfiguration Complete! Master files are located in: {CONFIG_DIR}")
    print("1. MASTER_ASSETS.csv    (Use this to populate 'Room Number' dropdowns)")
    print("2. MASTER_CUSTOMERS.csv (Use this to lookup 'Customer Details')")
    print("3. MASTER_SERVICES.csv  (Use this for 'Calculation Formulas')")

if __name__ == "__main__":
    setup_master_config()
