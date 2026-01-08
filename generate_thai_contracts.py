import sqlite3
import random
from datetime import datetime, timedelta

DB_PATH = 'hotel_system/backend/hotel.db'

def create_connection():
    return sqlite3.connect(DB_PATH)

def generate_thai_data():
    conn = create_connection()
    cursor = conn.cursor()

    print("กำลังเริ่มกระบวนการสร้างข้อมูลสัญญาเช่า (ภาษาไทย)...")

    # 1. ดึงข้อมูลลูกค้าและห้องพักที่มีอยู่
    cursor.execute("SELECT id FROM customers")
    customer_ids = [row[0] for row in cursor.fetchall()]

    cursor.execute("SELECT id, price_monthly FROM rooms WHERE price_monthly > 0") # เอาเฉพาะห้องที่มีราคาเช่ารายเดือน
    room_data = cursor.fetchall() # [(id, price), ...]

    if not customer_ids or not room_data:
        print("❌ ไม่พบข้อมูลลูกค้าหรือห้องพัก กรุณาตรวจสอบฐานข้อมูล")
        return

    # 2. เตรียมรายการสถานะภาษาไทย
    statuses = ['กำลังเช่า', 'กำลังเช่า', 'กำลังเช่า', 'ค้างชำระ', 'รอต่อสัญญา', 'ย้ายออกแล้ว'] # ถ่วงน้ำหนักให้ 'กำลังเช่า' เยอะหน่อย

    # 3. ล้างข้อมูลเก่า (Optional - แต่ทำเพื่อให้ Clean)
    # cursor.execute("DELETE FROM monthly_contracts") 
    # print("ล้างข้อมูลสัญญาเก่าเรียบร้อย...")

    # 4. สุ่มสร้างสัญญาใหม่
    new_contracts = []
    # ใช้ห้องที่มีอยู่เป็นฐาน (1 ห้อง 1 สัญญาปัจจุบัน)
    for room_id, price in room_data:
        # สุ่มว่าจะให้ห้องนี้มีคนเช่าไหม (80% มีคนเช่า)
        if random.random() > 0.2:
            cust_id = random.choice(customer_ids)
            status = random.choice(statuses)
            
            # วันที่เริ่มสัญญา (ย้อนหลัง 1-12 เดือน)
            start_date = datetime.now() - timedelta(days=random.randint(30, 365))
            start_date_str = start_date.strftime('%Y-%m-%d')
            
            # วันสิ้นสุด (ถ้ายังเช่าอยู่ ให้เป็น NULL หรืออนาคต, ถ้าย้ายออก ให้เป็นอดีต)
            end_date_str = None
            if status == 'ย้ายออกแล้ว':
                end_date = start_date + timedelta(days=random.randint(30, 180))
                end_date_str = end_date.strftime('%Y-%m-%d')

            # เงินประกัน (2 เท่าของค่าเช่า หรือ 0)
            deposit = price * 2

            new_contracts.append((
                cust_id, room_id, start_date_str, end_date_str, 
                deposit, price, status
            ))

    # 5. บันทึกลงฐานข้อมูล
    cursor.executemany("""
        INSERT INTO monthly_contracts (customer_id, room_id, start_date, end_date, deposit_amount, monthly_rate, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, new_contracts)

    conn.commit()
    print(f"✅ สร้างสัญญาเช่าใหม่จำนวน {len(new_contracts)} รายการ เรียบร้อยแล้ว")
    
    # ตรวจสอบผลลัพธ์
    cursor.execute("SELECT status, COUNT(*) FROM monthly_contracts GROUP BY status")
    print("\nสรุปสถานะสัญญา (ภาษาไทย):")
    for row in cursor.fetchall():
        print(f"- {row[0]}: {row[1]} รายการ")

    conn.close()

if __name__ == '__main__':
    generate_thai_data()
