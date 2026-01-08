import os
import pandas as pd
import time
from sqlalchemy.orm import Session
from ..database import SessionLocal, engine
from ..models import hotel as models
from .migrator import get_drive_service, find_best_column
import datetime

def import_staff_from_2024(db: Session):
    report = {
        "staff_created": 0,
        "staff_updated": 0,
        "payroll_records": 0,
        "errors": [],
        "timestamp": datetime.datetime.now().isoformat()
    }
    
    try:
        drive_service, sheets_service = get_drive_service()
        
        # 1. ค้นหาไฟล์ "สรุปจ่ายเงินเดือน 2024"
        print("Searching for file: สรุปจ่ายเงินเดือน 2024...")
        results = drive_service.files().list(
            q="name contains 'สรุปจ่ายเงินเดือน 2024' and mimeType='application/vnd.google-apps.spreadsheet'",
            fields="files(id, name)").execute()
        items = results.get('files', [])
        
        if not items:
            return {"error": "File 'สรุปจ่ายเงินเดือน 2024' not found."}
            
        file_id = items[0]['id']
        print(f"Found file: {items[0]['name']}")

        sheet_metadata = sheets_service.spreadsheets().get(spreadsheetId=file_id).execute()
        sheets = sheet_metadata.get('sheets', '')
        
        for sheet in sheets:
            sheet_title = sheet['properties']['title']
            print(f"Processing Sheet: {sheet_title}")
            time.sleep(0.5)
            
            try:
                result = sheets_service.spreadsheets().values().get(
                    spreadsheetId=file_id, range=sheet_title).execute()
                rows = result.get('values', [])
                
                if not rows or len(rows) < 2: continue
                
                # --- ค้นหาบรรทัด Header ---
                header_idx = -1
                for i, row in enumerate(rows):
                    row_str = " ".join([str(x) for x in row])
                    if 'รายชื่อ' in row_str or 'ลำดับ' in row_str:
                        header_idx = i
                        break
                
                if header_idx == -1:
                    print(f"Skipping {sheet_title}: No headers found")
                    continue
                
                headers = [str(h).strip().lower() for h in rows[header_idx]]
                data_rows = rows[header_idx + 1:]
                
                # Robust DataFrame Creation
                cleaned_data = []
                for r in data_rows:
                    if len(r) > len(headers):
                        cleaned_data.append(r[:len(headers)])
                    elif len(r) < len(headers):
                        cleaned_data.append(r + [''] * (len(headers) - len(r)))
                    else:
                        cleaned_data.append(r)
                
                df = pd.DataFrame(cleaned_data, columns=headers).fillna('')
                
                # ค้นหาคอลัมน์สำคัญ
                name_col = find_best_column(df.columns, ['รายชื่อ', 'พนักงาน', 'name', 'employee'])
                pos_col = find_best_column(df.columns, ['ตำแหน่ง', 'position', 'role'])
                sal_col = find_best_column(df.columns, ['ยอดจ่ายจริง', 'สุทธิ', 'net', 'จ่ายจริง', 'salary'])
                
                if name_col:
                    for _, row in df.iterrows():
                        full_name = str(row[name_col]).strip()
                        # ข้ามแถวที่ไม่ใช่รายชื่อคน
                        if not full_name or any(x in full_name for x in ['รวม', 'total', 'nan', 'บาท', 'ลำดับ', 'รายชื่อ']): continue
                        
                        # คลีนชื่อ (กรณีมีตัวเลขลำดับนำหน้า)
                        full_name = re.sub(r'^\d+[\s.]*', '', full_name).strip()
                        if not full_name: continue

                        staff = db.query(models.Staff).filter(models.Staff.name == full_name).first()
                        
                        salary = 0.0
                        if sal_col:
                            try:
                                s_val = str(row[sal_col]).replace(',','').replace('฿','').replace(' ','').strip()
                                if s_val and s_val != '-':
                                    salary = float(s_val)
                            except: pass

                        if not staff:
                            staff = models.Staff(
                                name=full_name,
                                position=str(row[pos_col]).strip() if pos_col else "Staff",
                                salary_base=salary if salary > 0 else 0.0,
                                hire_date=datetime.date(2024, 1, 1)
                            )
                            db.add(staff)
                            db.flush()
                            report["staff_created"] += 1
                        else:
                            if salary > 0: staff.salary_base = salary
                            if pos_col and row[pos_col]: staff.position = str(row[pos_col]).strip()
                            report["staff_updated"] += 1
                            
                        if salary > 0:
                            db.add(models.Transaction(
                                date=datetime.date.today(),
                                category='Salary',
                                amount=salary,
                                item_name=f"Salary - {full_name} ({sheet_title})",
                                reference_id=f"STAFF_{staff.id}",
                                remark=f"Imported from {sheet_title} 2024"
                            ))
                            report["payroll_records"] += 1
                
                db.commit()

            except Exception as e:
                report["errors"].append(f"Sheet {sheet_title}: {str(e)}")

    except Exception as e:
        report["errors"].append(str(e))
        
    return report

import re
