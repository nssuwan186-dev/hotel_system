import os
import json
import pandas as pd
import time
from sqlalchemy.orm import Session
from ..database import SessionLocal, engine
from ..models import hotel as models
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
import datetime

SCOPES = ['https://www.googleapis.com/auth/drive.readonly', 'https://www.googleapis.com/auth/spreadsheets.readonly']
CREDENTIALS_FILE = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "credentials.json")

def get_drive_service():
    if not os.path.exists(CREDENTIALS_FILE):
        raise FileNotFoundError(f"Credentials file not found at {CREDENTIALS_FILE}")
    creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
    return build('drive', 'v3', credentials=creds), build('sheets', 'v4', credentials=creds)

def find_best_column(df_cols, keywords):
    """ช่วยค้นหาคอลัมน์ที่ใกล้เคียงที่สุดจาก Keywords"""
    for col in df_cols:
        col_lower = str(col).lower().strip()
        if any(k in col_lower for k in keywords):
            return col
    return None

def scan_and_migrate(db: Session):
    report = {
        "files_scanned": 0,
        "customers_imported": 0,
        "rooms_imported": 0,
        "finance_imported": 0,
        "errors": [],
        "timestamp": datetime.datetime.now().isoformat()
    }

    try:
        drive_service, sheets_service = get_drive_service()
        results = drive_service.files().list(
            q="mimeType='application/vnd.google-apps.spreadsheet'",
            pageSize=100, fields="nextPageToken, files(id, name)").execute()
        items = results.get('files', [])
        report["files_scanned"] = len(items)

        # Pre-load existing data to avoid duplicates
        existing_rooms = {r.room_number for r in db.query(models.Room).all()}
        existing_customers = {c.phone for c in db.query(models.Customer).filter(models.Customer.phone != None).all()}

        for file in items:
            print(f"Processing: {file['name']}")
            time.sleep(1.5) # Prevent Rate Limiting
            
            try:
                sheet_metadata = sheets_service.spreadsheets().get(spreadsheetId=file['id']).execute()
                sheets = sheet_metadata.get('sheets', '')
                
                for sheet in sheets:
                    sheet_title = sheet['properties']['title']
                    result = sheets_service.spreadsheets().values().get(
                        spreadsheetId=file['id'], range=sheet_title).execute()
                    rows = result.get('values', [])

                    if not rows or len(rows) < 2: continue

                    # แก้ไขปัญหา Column Mismatch โดยการใช้ DataFrame แบบยืดหยุ่น
                    raw_df = pd.DataFrame(rows[1:])
                    # ใช้แถวแรกของไฟล์เป็น Headers จริงๆ
                    actual_headers = rows[0]
                    # ตัดคอลัมน์ของ DF ให้เท่ากับ Headers ที่พบจริง
                    raw_df = raw_df.iloc[:, :len(actual_headers)]
                    raw_df.columns = actual_headers
                    
                    df = raw_df.fillna('')
                    df.columns = [str(c).lower().strip() for c in df.columns]

                    # 1. Customer Migration (Smart Matching)
                    name_col = find_best_column(df.columns, ['ลูกค้า', 'customer', 'guest', 'ชื่อ'])
                    phone_col = find_best_column(df.columns, ['phone', 'tel', 'เบอร์', 'mobile'])
                    
                    if name_col:
                        for _, row in df.iterrows():
                            name = str(row[name_col]).strip()
                            if not name or name.lower() in ['nan', 'none', '']: continue
                            
                            phone = str(row[phone_col]).strip() if phone_col and row[phone_col] else None
                            if phone and phone in existing_customers: continue
                            
                            db.add(models.Customer(
                                name=name, phone=phone,
                                behavior_data={"source": file['name'], "sheet": sheet_title}
                            ))
                            if phone: existing_customers.add(phone)
                            report["customers_imported"] += 1

                    # 2. Room Migration
                    room_col = find_best_column(df.columns, ['ห้อง', 'room', 'number', 'เลขห้อง'])
                    if room_col:
                        for _, row in df.iterrows():
                            room_num = str(row[room_col]).strip()
                            if not room_num or room_num in existing_rooms: continue
                            
                            db.add(models.Room(room_number=room_num, status="available"))
                            existing_rooms.add(room_num)
                            report["rooms_imported"] += 1

                    # 3. Finance Migration
                    amt_col = find_best_column(df.columns, ['amount', 'เงิน', 'ยอด', 'ราคา'])
                    if amt_col and not room_col: # ป้องกันสับสนกับราคาห้อง
                        for _, row in df.iterrows():
                            try:
                                val = str(row[amt_col]).replace(',','').replace('฿','').strip()
                                amt = float(val)
                                db.add(models.Transaction(
                                    date=datetime.date.today(),
                                    category='Income' if amt > 0 else 'Expense',
                                    amount=abs(amt),
                                    item_name=sheet_title,
                                    remark=f"Imported from {file['name']}"
                                ))
                                report["finance_imported"] += 1
                            except: continue

                db.commit() # Commit per file

            except Exception as e:
                if "429" in str(e):
                    print("Rate limit hit, sleeping for 30s...")
                    time.sleep(30)
                report["errors"].append(f"File {file['name']}: {str(e)}")

    except Exception as e:
        report["errors"].append(f"Global: {str(e)}")
        
    return report