import pandas as pd
import os
import json
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# Config Paths
CONFIG_DIR = 'hotel_system/MASTER_DATA_CONFIG'
CREDENTIALS_FILE = 'hotel_system/backend/credentials.json'
OUTPUT_XLSX = 'Hotel_ERP_Prototype_TH.xlsx'

def get_google_service():
    if not os.path.exists(CREDENTIALS_FILE):
        print("Error: Credentials file not found.")
        return None
    creds = Credentials.from_service_account_file(
        CREDENTIALS_FILE, 
        scopes=['https://www.googleapis.com/auth/drive', 'https://www.googleapis.com/auth/spreadsheets']
    )
    return build('drive', 'v3', credentials=creds)

def create_thai_erp_excel():
    print("Creating Thai ERP Excel file with formulas...")
    
    with pd.ExcelWriter(OUTPUT_XLSX, engine='openpyxl') as writer:
        
        # --------------------------------------------------------
        # SHEET 1: ฐานข้อมูลลูกค้า (Master Customers)
        # --------------------------------------------------------
        df_cust = pd.read_csv(f'{CONFIG_DIR}/MASTER_CUSTOMERS.csv')
        # Rename to Thai
        df_cust.columns = ['รหัสลูกค้า', 'ชื่อ-นามสกุล', 'เบอร์โทรศัพท์', 'เลขบัตรประชาชน', 'ที่อยู่ตามทะเบียนบ้าน', 'ระดับสมาชิก', 'สถานะข้อมูล']
        df_cust.to_excel(writer, sheet_name='ฐานข้อมูลลูกค้า', index=False)
        
        # --------------------------------------------------------
        # SHEET 2: ข้อมูลห้องพักและบ้านพัก (Master Assets)
        # --------------------------------------------------------
        df_asset = pd.read_csv(f'{CONFIG_DIR}/MASTER_ASSETS.csv')
        df_asset.columns = ['รหัสทรัพย์สิน', 'ประเภท', 'หมายเลขห้อง/บ้าน', 'ราคาเช่ารายวัน (บาท)', 'ราคาเช่ารายเดือน (บาท)', 'สถานะปัจจุบัน']
        df_asset.to_excel(writer, sheet_name='ข้อมูลห้องพัก', index=False)
        
        # --------------------------------------------------------
        # SHEET 3: อัตราค่าบริการกลาง (Master Services)
        # --------------------------------------------------------
        df_svc = pd.read_csv(f'{CONFIG_DIR}/MASTER_SERVICES.csv')
        df_svc.columns = ['รหัสบริการ', 'รายการ', 'ราคาต่อหน่วย (บาท)', 'หน่วยนับ']
        df_svc.to_excel(writer, sheet_name='อัตราค่าบริการ', index=False)

        # --------------------------------------------------------
        # SHEET 4: แบบฟอร์มออกบิล (Billing Template)
        # --------------------------------------------------------
        # สร้าง Dummy DataFrame สำหรับโครงสร้างบิล
        bill_structure = {
            'รายการ': [
                '---------------- ข้อมูลลูกค้า ----------------',
                'รหัสลูกค้า (กรอกที่นี่):',
                'ชื่อลูกค้า (ขึ้นอัตโนมัติ):',
                'เบอร์โทร (ขึ้นอัตโนมัติ):',
                '---------------- ข้อมูลห้องพัก ----------------',
                'รหัสห้องพัก (กรอกที่นี่):',
                'หมายเลขห้อง (ขึ้นอัตโนมัติ):',
                'ค่าเช่ารายเดือน (ขึ้นอัตโนมัติ):',
                '---------------- รายการมิเตอร์ ----------------',
                'หน่วยค่าไฟที่ใช้:',
                'หน่วยค่าน้ำที่ใช้:',
                '---------------- สรุปยอด ----------------',
                'รวมเป็นเงินทั้งสิ้น:'
            ],
            'ข้อมูล/คำนวณ': [
                '', 
                'CUST-00001', # ตัวอย่าง Input
                '=VLOOKUP(B2, ฐานข้อมูลลูกค้า!A:G, 2, FALSE)', # สูตรดึงชื่อ
                '=VLOOKUP(B2, ฐานข้อมูลลูกค้า!A:G, 3, FALSE)', # สูตรดึงเบอร์
                '',
                'ASSET-A101', # ตัวอย่าง Input ห้อง
                '=VLOOKUP(B6, ข้อมูลห้องพัก!A:F, 3, FALSE)', # สูตรดึงเลขห้อง
                '=VLOOKUP(B6, ข้อมูลห้องพัก!A:F, 5, FALSE)', # สูตรดึงราคา
                '',
                '100', # Input หน่วยไฟ
                '15',  # Input หน่วยน้ำ
                '',
                '=B8 + (B10 * 7) + (B11 * 18)' # สูตรคำนวณคร่าวๆ (Hardcode 7, 18 ไปก่อนใน Excel เพราะดึงข้าม Sheet ยากถ้าไม่ใช้ Named Range)
            ],
            'หมายเหตุ': [
                '',
                '<-- ลองเปลี่ยนรหัสลูกค้าตรงนี้',
                '<-- สูตร VLOOKUP ทำงานอัตโนมัติ',
                '',
                '',
                '<-- ลองเปลี่ยนรหัสห้องตรงนี้',
                '',
                '',
                '',
                '<-- กรอกเลขมิเตอร์',
                '',
                '',
                'ค่าเช่า + (ไฟx7) + (น้ำx18)'
            ]
        }
        df_bill = pd.DataFrame(bill_structure)
        df_bill.to_excel(writer, sheet_name='ทดสอบออกบิล', index=False)
        
    print(f"File {OUTPUT_XLSX} created locally.")

def upload_to_drive():
    service = get_google_service()
    if not service: return
    
    file_metadata = {
        'name': 'ระบบบริหารโรงแรม_Master_ERP_Prototype',
        'mimeType': 'application/vnd.google-apps.spreadsheet' # แปลงเป็น Google Sheet อัตโนมัติเพื่อให้สูตรทำงาน
    }
    
    media = MediaFileUpload(OUTPUT_XLSX, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    
    print("Uploading to Google Drive...")
    try:
        file = service.files().create(body=file_metadata, media_body=media, fields='id, webViewLink').execute()
        print(f"\n✅ Upload Complete!")
        print(f"File ID: {file.get('id')}")
        print(f"Open this link to test: {file.get('webViewLink')}")
    except Exception as e:
        print(f"Upload failed: {e}")

if __name__ == "__main__":
    create_thai_erp_excel()
    upload_to_drive()
