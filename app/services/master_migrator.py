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
import re

SCOPES = ['https://www.googleapis.com/auth/drive.readonly', 'https://www.googleapis.com/auth/spreadsheets.readonly']
CREDENTIALS_FILE = os.path.join(os.path.dirname(__file__), '../../credentials.json')

def get_drive_service():
    if not os.path.exists(CREDENTIALS_FILE):
        raise FileNotFoundError(f"Credentials file not found at {CREDENTIALS_FILE}")
    creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
    return build('drive', 'v3', credentials=creds), build('sheets', 'v4', credentials=creds)

def find_best_column(df_cols, keywords):
    for col in df_cols:
        col_lower = str(col).lower().strip()
        if any(k in col_lower for k in keywords):
            return col
    return None

def run_master_migration(db: Session):
    report = {
        "status": "Starting",
        "files_found": 0,
        "customers_imported": 0,
        "rooms_imported": 0,
        "errors": [],
        "timestamp": datetime.datetime.now().isoformat()
    }

    try:
        drive_service, sheets_service = get_drive_service()
        print("🚀 AI Discovery: Scanning Google Drive for Hotel Data...")
        
        results = drive_service.files().list(
            q="mimeType='application/vnd.google-apps.spreadsheet'",
            pageSize=100, fields="nextPageToken, files(id, name)").execute()
        items = results.get('files', [])
        report["files_found"] = len(items)

        # Pre-load for dedup
        existing_rooms = {r.room_number for r in db.query(models.Room).all()}
        existing_customers = {c.phone for c in db.query(models.Customer).filter(models.Customer.phone != None).all()}

        for file in items:
            filename = file['name']
            file_id = file['id']
            print(f"📄 Processing File: {filename}")
            
            try:
                time.sleep(1) # Quota protection
                sheet_metadata = sheets_service.spreadsheets().get(spreadsheetId=file_id).execute()
                sheets = sheet_metadata.get('sheets', '')
                
                for sheet in sheets:
                    title = sheet['properties']['title']
                    result = sheets_service.spreadsheets().values().get(spreadsheetId=file_id, range=title).execute()
                    rows = result.get('values', [])

                    if not rows or len(rows) < 2: continue

                    # ETL & Mapping
                    headers = [str(h).lower().strip() for h in rows[0]]
                    df = pd.DataFrame(rows[1:])
                    df = df.iloc[:, :len(headers)]
                    df.columns = headers
                    df = df.fillna('')

                    # Detection Logic
                    is_customer_data = any(x in " ".join(headers) for x in ['ลูกค้า', 'customer', 'guest', 'ชื่อ', 'เบอร์'])
                    is_room_data = any(x in " ".join(headers) for x in ['ห้อง', 'room', 'เลขห้อง'])

                    if is_customer_data:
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
                                    behavior_data={"source": filename, "sheet": title, "ai_ready": True}
                                ))
                                if phone: existing_customers.add(phone)
                                report["customers_imported"] += 1

                    if is_room_data:
                        room_col = find_best_column(df.columns, ['ห้อง', 'room', 'number', 'เลขห้อง'])
                        if room_col:
                            for _, row in df.iterrows():
                                room_num = str(row[room_col]).strip()
                                if not room_num or room_num in existing_rooms: continue
                                db.add(models.Room(room_number=room_num, status="available"))
                                existing_rooms.add(room_num)
                                report["rooms_imported"] += 1
                
                db.commit()

            except Exception as e:
                report["errors"].append(f"File {filename}: {str(e)}")

        report["status"] = "Success"
    except Exception as e:
        report["status"] = "Failed"
        report["errors"].append(f"Global: {str(e)}")
    
    return report
