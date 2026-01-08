import sqlite3
import pandas as pd

DB_PATH = 'hotel_system/backend/hotel.db'

def finalize_data():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("🧹 Cleaning and Translating Data to Thai...")

    # 1. แปลงสถานะห้องพัก (Rooms)
    cursor.execute("UPDATE rooms SET status = 'ว่าง' WHERE status = 'available'")
    cursor.execute("UPDATE rooms SET status = 'มีคนเช่า' WHERE status = 'occupied'")
    cursor.execute("UPDATE rooms SET status = 'ปิดปรับปรุง' WHERE status = 'maintenance'")

    # 2. แปลงสถานะสัญญา (Contracts)
    cursor.execute("UPDATE monthly_contracts SET status = 'กำลังเช่า' WHERE status = 'active'")
    cursor.execute("UPDATE monthly_contracts SET status = 'ย้ายออกแล้ว' WHERE status = 'closed'")
    cursor.execute("UPDATE monthly_contracts SET status = 'ค้างชำระ' WHERE status = 'pending'") # สมมติ mapping

    # 3. แปลงหมวดหมู่การเงิน (Transactions)
    cursor.execute("UPDATE transactions SET category = 'รายรับ' WHERE category = 'Income'")
    cursor.execute("UPDATE transactions SET category = 'รายจ่าย' WHERE category = 'Expense'")

    # 4. แปลงประเภทลูกค้า (Customers)
    cursor.execute("UPDATE customers SET customer_type = 'สมาชิกทั่วไป' WHERE customer_type = 'regular'")
    cursor.execute("UPDATE customers SET customer_type = 'VIP' WHERE customer_type = 'vip'")
    
    # 5. ลบลูกค้าข้อมูลขยะ (ชื่อเป็นเดือน)
    garbage_names = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']
    placeholders = ', '.join(['?'] * len(garbage_names))
    cursor.execute(f"DELETE FROM customers WHERE name IN ({placeholders})", garbage_names)
    print(f"🗑️ Deleted {cursor.rowcount} garbage customer records.")

    conn.commit()
    conn.close()
    print("✅ Data translation complete.")

if __name__ == "__main__":
    finalize_data()
