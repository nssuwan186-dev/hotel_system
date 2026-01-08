import sqlite3
import pandas as pd
import os

DB_PATH = 'hotel_system/backend/hotel.db'
EXPORT_DIR = 'hotel_system/erp_export_tagged'

def create_customer_master_data():
    print("Generating Customer Master Data (Pure Identity)...")
    
    conn = sqlite3.connect(DB_PATH)
    
    # ดึงข้อมูลเฉพาะส่วนที่เป็น Identity จริงๆ ไม่เอาประวัติการจองหรือข้อมูลขยะ
    query = """
        SELECT 
            'CUST-' || printf('%05d', id) as Master_ID, -- รหัสประจำตัวตลอดชีพ
            name as Full_Name,
            phone as Mobile_No,
            id_card as National_ID,
            address as Home_Address,
            customer_type as Membership_Tier,
            email as Email,
            -- เพิ่มช่องว่างสำหรับ Note ส่วนตัวที่ไม่เกี่ยวกับระบบ
            '' as Personal_Preference_Note,
            -- Checksum เพื่อเช็คความสมบูรณ์ (เช่น มีเบอร์โทรไหม)
            CASE WHEN phone IS NOT NULL AND phone != '' THEN 'Verified' ELSE 'Incomplete' END as Profile_Status
        FROM customers
        ORDER BY id
    """
    
    df_master = pd.read_sql_query(query, conn)
    
    # Save as the "Golden Record" file
    output_path = f'{EXPORT_DIR}/MASTER_CUSTOMER_DB.csv'
    df_master.to_csv(output_path, index=False, encoding='utf-8-sig')
    
    print(f"Customer Master DB created at: {output_path}")
    print(f"Total Profiles: {len(df_master)}")
    print("This file acts as the 'Single Source of Truth' for autocomplete/lookup.")

if __name__ == "__main__":
    create_customer_master_data()
