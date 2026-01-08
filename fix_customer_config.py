import sqlite3
import pandas as pd

DB_PATH = 'hotel_system/backend/hotel.db'
CONFIG_DIR = 'hotel_system/MASTER_DATA_CONFIG'

def regenerate_customer_master():
    conn = sqlite3.connect(DB_PATH)
    print("Regenerating Master Customers with Status Column...")
    
    # เพิ่ม Case When เพื่อเช็ค Status
    df_customers = pd.read_sql_query("""
        SELECT 
            'CUST-' || printf('%05d', id) as Customer_ID,
            name as Full_Name,
            phone as Mobile_No,
            id_card as National_ID,
            address as Permanent_Address,
            customer_type as Default_Tier,
            CASE 
                WHEN phone IS NOT NULL AND phone != '' THEN 'Verified' 
                ELSE 'Incomplete' 
            END as Profile_Status
        FROM customers
    """, conn)
    
    df_customers.to_csv(f'{CONFIG_DIR}/MASTER_CUSTOMERS.csv', index=False, encoding='utf-8-sig')
    print("Master Customer File Updated.")

if __name__ == "__main__":
    regenerate_customer_master()
