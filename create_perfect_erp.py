import pandas as pd
import sqlite3
import os

# Config Paths
DB_PATH = 'hotel.db'
OUTPUT_DIR = 'READY_TO_USE_ERP'

def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)

def generate_perfect_erp_kit():
    print("Initializing ERP Starter Kit Generation...")
    ensure_dir(OUTPUT_DIR)
    conn = sqlite3.connect(DB_PATH)

    # =========================================================
    # PART 1: GENERATE THAI CSV DATA FILES
    # =========================================================
    
    # 1.1 ฐานข้อมูลลูกค้า (Customers)
    print("Exporting: 1_ฐานข้อมูลลูกค้า.csv")
    df_cust = pd.read_sql_query("""
        SELECT 
            'CUST-' || printf('%05d', id) as รหัสลูกค้า,
            name as ชื่อ_นามสกุล,
            phone as เบอร์โทรศัพท์,
            id_card as เลขบัตรประชาชน,
            address as ที่อยู่,
            customer_type as ประเภทสมาชิก,
            CASE WHEN phone IS NOT NULL AND phone != '' THEN 'ยืนยันแล้ว' ELSE 'ข้อมูลไม่ครบ' END as สถานะข้อมูล
        FROM customers
    """, conn)
    df_cust.to_csv(f'{OUTPUT_DIR}/1_ฐานข้อมูลลูกค้า.csv', index=False, encoding='utf-8-sig')

    # 1.2 ข้อมูลห้องพัก (Assets)
    print("Exporting: 2_ข้อมูลห้องพักและบ้าน.csv")
    df_assets = pd.read_sql_query("""
        SELECT 
            'ROOM-' || room_number as รหัสทรัพย์สิน,
            CASE WHEN room_number LIKE 'H%' THEN 'บ้านพัก' ELSE 'ห้องพัก' END as ประเภท,
            room_number as หมายเลข,
            price_daily as ราคาเช่ารายวัน,
            price_monthly as ราคาเช่ารายเดือน,
            status as สถานะปัจจุบัน
        FROM rooms
    """, conn)
    df_assets.to_csv(f'{OUTPUT_DIR}/2_ข้อมูลห้องพักและบ้าน.csv', index=False, encoding='utf-8-sig')

    # 1.3 บันทึกการเงิน (Finance)
    print("Exporting: 3_บันทึกรายรับรายจ่าย.csv")
    df_fin = pd.read_sql_query("""
        SELECT 
            'TXN-' || printf('%06d', id) as รหัสธุรกรรม,
            date as วันที่,
            category as หมวดหมู่,
            item_name as รายการ,
            amount as จำนวนเงิน,
            remark as หมายเหตุ
        FROM transactions
    """, conn)
    df_fin.to_csv(f'{OUTPUT_DIR}/3_บันทึกรายรับรายจ่าย.csv', index=False, encoding='utf-8-sig')

    # 1.4 สัญญาเช่า (Contracts)
    print("Exporting: 4_สัญญาเช่ารายเดือน.csv")
    df_cont = pd.read_sql_query("""
        SELECT 
            'CONT-' || printf('%05d', mc.id) as เลขที่สัญญา,
            c.name as ผู้เช่า,
            r.room_number as ห้องที่เช่า,
            mc.monthly_rate as ค่าเช่าตกลง,
            mc.start_date as วันเริ่มสัญญา,
            mc.status as สถานะสัญญา
        FROM monthly_contracts mc
        LEFT JOIN customers c ON mc.customer_id = c.id
        LEFT JOIN rooms r ON mc.room_id = r.id
    """, conn)
    df_cont.to_csv(f'{OUTPUT_DIR}/4_สัญญาเช่ารายเดือน.csv', index=False, encoding='utf-8-sig')

    # =========================================================
    # PART 2: GENERATE EXCEL TEMPLATE (WITH FORMULAS)
    # =========================================================
    print("Generating: ระบบบริหารโรงแรม_Template.xlsx (With Formulas)")
    
    excel_path = f'{OUTPUT_DIR}/ระบบบริหารโรงแรม_Template.xlsx'
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        
        # Sheet 1: หน้าจอทำงาน (Workspace)
        # สร้างฟอร์มเปล่าๆ ไว้ให้กรอก
        workspace_data = {
            'A': ['ระบบออกบิลอัตโนมัติ', 'รหัสลูกค้า:', 'ชื่อลูกค้า:', 'เบอร์โทร:', '', 'รหัสห้องพัก:', 'หมายเลขห้อง:', 'ราคามาตรฐาน:', '', 'หน่วยไฟ:', 'หน่วยน้ำ:', '', 'รวมเป็นเงิน:'],
            'B': ['', 'CUST-00001', '=VLOOKUP(B2,ฐานข้อมูลลูกค้า!A:G,2,FALSE)', '=VLOOKUP(B2,ฐานข้อมูลลูกค้า!A:G,3,FALSE)', '', 'ROOM-A101', '=VLOOKUP(B6,ข้อมูลห้องพัก!A:F,3,FALSE)', '=VLOOKUP(B6,ข้อมูลห้องพัก!A:F,5,FALSE)', '', '0', '0', '', '=B8 + (B10*7) + (B11*18)']
        }
        df_ws = pd.DataFrame(workspace_data)
        df_ws.to_excel(writer, sheet_name='หน้าจอออกบิล', index=False, header=False)
        
        # Sheet 2: Dashboard
        dash_data = {
            'รายการสรุป': ['จำนวนลูกค้าทั้งหมด', 'จำนวนห้องพักทั้งหมด', 'รายได้รวมทั้งหมด', 'จำนวนสัญญาเช่า'],
            'ค่า (คำนวณอัตโนมัติ)': [
                '=COUNTA(ฐานข้อมูลลูกค้า!A:A)-1', 
                '=COUNTA(ข้อมูลห้องพัก!A:A)-1', 
                '=SUM(บันทึกการเงิน!E:E)', 
                '=COUNTA(สัญญาเช่า!A:A)-1'
            ]
        }
        df_dash = pd.DataFrame(dash_data)
        df_dash.to_excel(writer, sheet_name='ภาพรวมระบบ', index=False)
        
        # Sheet 3-6: Empty Headers for CSV Import
        # สร้างแค่หัวตารางไว้ เวลาลูกค้า Import CSV จะได้วางได้เลย
        pd.DataFrame(columns=df_cust.columns).to_excel(writer, sheet_name='ฐานข้อมูลลูกค้า', index=False)
        pd.DataFrame(columns=df_assets.columns).to_excel(writer, sheet_name='ข้อมูลห้องพัก', index=False)
        pd.DataFrame(columns=df_fin.columns).to_excel(writer, sheet_name='บันทึกการเงิน', index=False)
        pd.DataFrame(columns=df_cont.columns).to_excel(writer, sheet_name='สัญญาเช่า', index=False)

    print("\n-------------------------------------------------------------")
    print(f"✅ SUCCESS! Ready-to-use Kit created at: {OUTPUT_DIR}")
    print("-------------------------------------------------------------")
    print("INSTRUCTIONS FOR USER:")
    print("1. Download the entire folder 'READY_TO_USE_ERP'")
    print("2. Upload 'ระบบบริหารโรงแรม_Template.xlsx' to Google Sheets first.")
    print("3. In Google Sheets, go to File > Import > Upload")
    print("4. Upload the 4 CSV files into their respective tabs (Customers, Rooms, etc.)")
    print("5. The formulas in 'หน้าจอออกบิล' will start working immediately!")

if __name__ == "__main__":
    generate_perfect_erp_kit()
