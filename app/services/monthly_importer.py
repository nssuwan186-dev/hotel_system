import os
import pandas as pd
from sqlalchemy.orm import Session
from ..database import SessionLocal, engine
from ..models import hotel as models
from .migrator import get_drive_service
from .smart_importer import smart_import_customer
import datetime

def deep_import_monthly(db: Session):
    report = {"customers_enriched": 0, "contracts_created": 0, "readings_imported": 0, "errors": []}
    
    try:
        drive_service, sheets_service = get_drive_service()
        results = drive_service.files().list(q="name contains 'DB-Hotel-FullSystem'", fields="files(id, name)").execute()
        if not results.get('files'): return {"error": "File not found"}
        file_id = results['files'][0]['id']

        # อ่าน Sheet ประวัติมิเตอร์น้ำ/ไฟ
        result = sheets_service.spreadsheets().values().get(spreadsheetId=file_id, range='ประวัติมิเตอร์น้ำ/ไฟ').execute()
        rows = result.get('values', [])
        
        # ตรรกะการอ่านแบบ Block (Data Mining)
        # ข้อมูลผู้เช่าหนึ่งคนมักจะกินพื้นที่ประมาณ 5-7 แถว
        for i in range(0, len(rows), 6):
            try:
                block = rows[i:i+6]
                if len(block) < 4: continue
                
                # พยายามหาเลขห้อง ชื่อ และเลขบัตรประชาชนในบล็อก (พิกัดมักจะอยู่คอลัมน์ขวาๆ)
                room_num = ""
                name = ""
                id_card = ""
                monthly_rate = 0.0
                
                # วิเคราะห์แถวที่ 1-4 เพื่อหาข้อมูลส่วนตัว
                for r in block:
                    r_str = " ".join([str(x) for x in r])
                    if 'หมายเลขห้อง' in r_str: room_num = str(r[-1]).strip()
                    if 'ชื่อ' in r_str and 'ชื่อ' == str(r[-2]).strip(): name = str(r[-1]).strip()
                    if 'เลขประจำตัวประชาชน' in r_str: id_card = str(r[-1]).replace(' ', '').strip()
                    if 'ค่าเช่า' in r_str: 
                        try: monthly_rate = float(str(r[1]).replace(',','')) # มกราคม
                        except: pass

                if not name or name == 'ชื่อ' or name == 'None': continue

                # 1. นำเข้า/อัปเดตลูกค้า (Enrich Profile ด้วยเลขบัตรประชาชน)
                customer, status = smart_import_customer(db, name=name, id_card=id_card)
                report["customers_enriched"] += 1
                
                # 2. ผูกห้องพัก
                room = db.query(models.Room).filter(models.Room.room_number == room_num).first()
                if not room and room_num:
                    room = models.Room(room_number=room_num, price_monthly=monthly_rate)
                    db.add(room)
                    db.flush()

                # 3. สร้างสัญญาเช่ารายเดือน
                if room:
                    contract = db.query(models.MonthlyContract).filter(models.MonthlyContract.customer_id == customer.id, models.MonthlyContract.room_id == room.id).first()
                    if not contract:
                        contract = models.MonthlyContract(
                            customer_id=customer.id,
                            room_id=room.id,
                            start_date=datetime.date(2024, 1, 1),
                            monthly_rate=monthly_rate,
                            status='active'
                        )
                        db.add(contract)
                        db.flush()
                        report["contracts_created"] += 1
                    
                    # 4. ดึงประวัติมิเตอร์ (ถ้ามีข้อมูลไฟฟ้า/น้ำในแถว)
                    # เราจะดึงข้อมูลมิเตอร์จากเดือนล่าสุดที่มี
                    for r in block:
                        if 'ค่ามิเตอร์ไฟ' in str(r[0]):
                            for m_idx in range(1, 13): # ม.ค. - ธ.ค.
                                if m_idx < len(r) and r[m_idx]:
                                    try:
                                        elec = float(str(r[m_idx]).replace(',',''))
                                        # เพิ่มมิเตอร์ย้อนหลัง
                                        db.add(models.MeterReading(
                                            contract_id=contract.id,
                                            reading_date=datetime.date(2024, m_idx, 1),
                                            electricity_meter=elec,
                                            water_meter=0 # จำลอง หรือดึงจากแถวถัดไป
                                        ))
                                        report["readings_imported"] += 1
                                    except: pass
                
                db.commit()
            except Exception as block_err:
                print(f"Block error at row {i}: {block_err}")

    except Exception as e:
        report["errors"].append(str(e))
    return report