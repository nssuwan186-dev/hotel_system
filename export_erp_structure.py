import sqlite3
import pandas as pd
import os

DB_PATH = 'hotel_system/backend/hotel.db'
EXPORT_DIR = 'hotel_system/erp_export'

def export_erp_modules():
    conn = sqlite3.connect(DB_PATH)
    
    # MODULE 1: CRM (Customer Master Data) - ข้อมูลลูกค้าเพียวๆ (Master Data)
    # ไม่รวมประวัติการจองหรือธุรกรรม เน้นระบุตัวตน (Identity)
    print("Exporting CRM Module (Master Data)...")
    df_customers = pd.read_sql_query("""
        SELECT 
            id as Customer_ID,
            name as Full_Name,
            phone as Mobile_No,
            email as Email,
            id_card as National_ID,
            address as Address,
            customer_type as Segment, -- Regular, Corporate, VIP
            company_id as Linked_Company_ID
        FROM customers
    """, conn)
    df_customers.to_csv(f'{EXPORT_DIR}/ERP_M01_Customer_Master.csv', index=False, encoding='utf-8-sig')

    # MODULE 2: ASSET MANAGEMENT (Room Master Data) - ทะเบียนทรัพย์สิน/ห้องพัก
    print("Exporting Asset Module...")
    df_rooms = pd.read_sql_query("""
        SELECT 
            id as Room_ID,
            room_number as Room_No,
            status as Current_Status, -- Available, Occupied, Maintenance
            price_daily as Std_Rate_Daily,
            price_monthly as Std_Rate_Monthly
        FROM rooms
    """, conn)
    df_rooms.to_csv(f'{EXPORT_DIR}/ERP_M02_Room_Master.csv', index=False, encoding='utf-8-sig')

    # MODULE 3: HR (Human Resources) - ทะเบียนพนักงาน
    print("Exporting HR Module...")
    df_staff = pd.read_sql_query("""
        SELECT 
            id as Staff_ID,
            name as Staff_Name,
            position as Role,
            salary_base as Base_Salary,
            hire_date as Join_Date
        FROM staff
    """, conn)
    df_staff.to_csv(f'{EXPORT_DIR}/ERP_M03_Staff_Master.csv', index=False, encoding='utf-8-sig')

    # MODULE 4: FINANCE (General Ledger/Transactions) - บัญชีและการเงิน
    # นี่คือ Transactional Data แยกออกมาจากข้อมูลลูกค้า
    print("Exporting Finance Module...")
    df_finance = pd.read_sql_query("""
        SELECT 
            id as Trans_ID,
            date as Date,
            category as Category, -- Income, Expense
            item_name as Description,
            amount as Amount,
            remark as Reference_Note
        FROM transactions
    """, conn)
    df_finance.to_csv(f'{EXPORT_DIR}/ERP_M04_Finance_Ledger.csv', index=False, encoding='utf-8-sig')

    # MODULE 5: PMS (Property Management System / Operations) - ประวัติการเข้าพักและการจอง
    # นี่คือส่วนที่เชื่อมโยง (Bridge) ระหว่าง Customer และ Room แต่แยกเป็น Table ต่างหาก
    print("Exporting PMS Module (Bookings)...")
    try:
        df_bookings = pd.read_sql_query("""
            SELECT 
                id as Booking_ID,
                room_id as Room_Ref_ID,
                customer_id as Customer_Ref_ID,
                guest_name as Actual_Guest_Name, -- กรณีคนจองกับคนพักคนละคน
                check_in as Check_In_Date,
                check_out as Check_Out_Date,
                booking_type as Type, -- Daily, Monthly
                status as Booking_Status
            FROM bookings
        """, conn)
        df_bookings.to_csv(f'{EXPORT_DIR}/ERP_M05_Booking_History.csv', index=False, encoding='utf-8-sig')
    except:
        print("No bookings found or error reading bookings.")

    print(f"\nERP Data Export Complete. Files saved in {EXPORT_DIR}")

if __name__ == "__main__":
    export_erp_modules()
