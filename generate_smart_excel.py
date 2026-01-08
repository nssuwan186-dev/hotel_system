import pandas as pd
import os
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from datetime import datetime

# Config
INPUT_DIR = 'hotel_system/READY_TO_USE_ERP'
OUTPUT_FILE = f'{INPUT_DIR}/ระบบบริหารโรงแรม_Smart_Edition.xlsx'

def create_smart_excel():
    print(f"Generate Excel with Timeline: {OUTPUT_FILE} ...")
    try:
        df_cust = pd.read_csv(f'{INPUT_DIR}/1_ฐานข้อมูลลูกค้า.csv')
        df_room = pd.read_csv(f'{INPUT_DIR}/2_ข้อมูลห้องพักและบ้าน.csv')
        df_txn = pd.read_csv(f'{INPUT_DIR}/3_บันทึกรายรับรายจ่าย.csv')
        df_cont = pd.read_csv(f'{INPUT_DIR}/4_สัญญาเช่ารายเดือน.csv')
        df_conf = pd.read_csv(f'{INPUT_DIR}/5_ข้อมูลบริษัทและการตั้งค่า.csv')
        df_staff = pd.read_csv(f'{INPUT_DIR}/6_ฐานข้อมูลพนักงาน.csv')
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    wb = Workbook()
    if 'Sheet' in wb.sheetnames: del wb['Sheet']

    # 1. Data Sheets
    sheets = {'DB_Customers': df_cust, 'DB_Rooms': df_room, 'DB_Contracts': df_cont, 'DB_Transactions': df_txn, 'DB_Config': df_conf, 'DB_Staff': df_staff}
    for name, df in sheets.items():
        ws = wb.create_sheet(name)
        for r in dataframe_to_rows(df, index=False, header=True): ws.append(r)

    # 2. Timeline Sheet
    ws_time = wb.create_sheet("ตารางห้องพัก_และการเงิน", 0)
    ws_time.freeze_panes = "C6"
    ws_time['A1'] = "TIMELINE รายวัน"
    # Header Dates
    for d in range(1, 32):
        ws_time.cell(row=2, column=2+d, value=d)
    # Rooms
    rooms = df_room['หมายเลข'].tolist()
    for i, r in enumerate(rooms):
        ws_time.cell(row=6+i, column=1, value=r)
        ws_time.cell(row=6+i, column=2, value="สถานะ")

    # 3. Billing Sheet (Simplified for restore)
    ws_bill = wb.create_sheet("หน้าออกบิล")
    ws_bill['B2'] = "ใบแจ้งหนี้"
    ws_bill['B5'] = "เลือกห้อง:"
    dv = DataValidation(type="list", formula1=f"=DB_Rooms!$C$2:$C${len(rooms)+1}", allow_blank=True)
    ws_bill.add_data_validation(dv)
    dv.add(ws_bill['C5'])

    wb.save(OUTPUT_FILE)
    print("✅ Excel restored.")

if __name__ == "__main__":
    create_smart_excel()