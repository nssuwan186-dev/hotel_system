import sqlite3
import pandas as pd
import os

DB_PATH = 'hotel_system/backend/hotel.db'
EXPORT_DIR = 'hotel_system/erp_export_tagged'

def refine_finance_structure():
    conn = sqlite3.connect(DB_PATH)
    
    print("Restructuring Finance Module to be the Single Source of Truth...")
    
    # ดึงข้อมูล Transaction และพยายามเชื่อมโยงกับ Customer/Room/Contract
    # หมายเหตุ: เนื่องจากข้อมูลเก่าบางส่วนอาจไม่มี Link ผมจะเตรียมโครงสร้างไว้รองรับข้อมูลใหม่
    query = """
        SELECT 
            'TXN-' || printf('%06d', t.id) as Transaction_ID,
            t.date as Date,
            t.category as Type,   -- Income / Expense
            t.amount as Amount,
            t.item_name as Description,
            
            -- ส่วนระบุตัวตน (Identity Tags) --
            -- กรณีมี Link ในอนาคตจะโชว์ตรงนี้ ตอนนี้เตรียมช่องว่างไว้ หรือดึงจาก Remark ถ้ามี
            CASE 
                WHEN t.remark LIKE '%Customer%' THEN 'CUST-?????' 
                ELSE '' 
            END as Payer_Tag,
            
            -- ส่วนระบุแหล่งที่มา (Source Context) --
            CASE 
                WHEN t.item_name LIKE '%Month%' THEN 'Monthly_Rent'
                WHEN t.item_name LIKE '%Room%' THEN 'Daily_Rent'
                ELSE 'General'
            END as Revenue_Stream,
            
            t.remark as Note
        FROM transactions t
    """
    
    df_finance = pd.read_sql_query(query, conn)
    
    # จัดเรียงคอลัมน์ใหม่ให้ใช้งานง่ายสำหรับฝ่ายบัญชี
    df_finance = df_finance[[
        'Transaction_ID', 
        'Date', 
        'Type', 
        'Revenue_Stream',  # คอลัมน์นี้สำคัญสำหรับแยก รายวัน/รายเดือน
        'Amount', 
        'Payer_Tag',       # ใครจ่าย (CUST-ID)
        'Description', 
        'Note'
    ]]
    
    output_path = f'{EXPORT_DIR}/M04_Finance_Master_Ledger.csv'
    df_finance.to_csv(output_path, index=False, encoding='utf-8-sig')
    
    print(f"Refined Finance Ledger saved to: {output_path}")
    print("Now you can filter 'Revenue_Stream' to separate Monthly vs Daily income easily.")

if __name__ == "__main__":
    refine_finance_structure()
