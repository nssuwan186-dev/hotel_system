import sqlite3
import pandas as pd
import random

DB_PATH = 'hotel_system/backend/hotel.db'
OUTPUT_DIR = 'hotel_system/READY_TO_USE_ERP'

def generate_employee_file():
    conn = sqlite3.connect(DB_PATH)
    
    print("Exporting: 6_ฐานข้อมูลพนักงาน.csv ...")
    
    # ดึงข้อมูลพนักงาน
    df_staff = pd.read_sql_query("SELECT * FROM staff", conn)
    
    # เพิ่มข้อมูลส่วนขาด (เบอร์โทร, สถานะ) เพื่อความสมบูรณ์ของแบบฟอร์ม
    # สร้างฟังก์ชันสุ่มเบอร์โทร
    def generate_fake_phone():
        return f"08{random.randint(1,9)}-{random.randint(100,999)}-{random.randint(1000,9999)}"

    df_staff['เบอร์โทรศัพท์'] = [generate_fake_phone() for _ in range(len(df_staff))]
    df_staff['สถานะการทำงาน'] = 'ปกติ' # สมมติให้ทุกคนทำงานปกติ
    
    # เปลี่ยนชื่อคอลัมน์ให้เป็นภาษาไทยสวยงาม
    df_staff = df_staff.rename(columns={
        'id': 'รหัสพนักงาน',
        'name': 'ชื่อ-นามสกุล',
        'position': 'ตำแหน่ง',
        'salary_base': 'เงินเดือนฐาน',
        'hire_date': 'วันที่เริ่มงาน'
    })

    # จัดลำดับคอลัมน์ใหม่
    df_staff = df_staff[['รหัสพนักงาน', 'ชื่อ-นามสกุล', 'ตำแหน่ง', 'เบอร์โทรศัพท์', 'เงินเดือนฐาน', 'วันที่เริ่มงาน', 'สถานะการทำงาน']]
    
    # Export
    df_staff.to_csv(f'{OUTPUT_DIR}/6_ฐานข้อมูลพนักงาน.csv', index=False, encoding='utf-8-sig')
    print(f"✅ Created employee file with {len(df_staff)} records.")
    
    conn.close()

if __name__ == "__main__":
    generate_employee_file()
