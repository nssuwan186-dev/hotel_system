import pandas as pd
from sqlalchemy.orm import Session
from ..database import engine
from ..models import hotel as models
import re

def audit_customer_data(db: Session):
    report = {
        "total_customers": 0,
        "missing_surnames": [], # ชื่อคำเดียว
        "phone_mismatches": [], # เบอร์เดียวกันแต่ชื่อไม่เหมือนกัน
        "potential_fakes": []   # ชื่อที่ดูเหมือนเป็นชื่อสมมติ
    }
    
    customers = db.query(models.Customer).all()
    report["total_customers"] = len(customers)
    
    # 1. ตรวจสอบชื่อคำเดียว (อาจขาดนามสกุล)
    for c in customers:
        name_parts = c.name.strip().split()
        if len(name_parts) == 1:
            report["missing_surnames"].append({"id": c.id, "name": c.name, "phone": c.phone})
            
        # 2. ตรวจสอบชื่อสมมติ (เช่น 'ลูกค้า', 'Guest', 'test', 'ไม่ระบุ')
        fake_keywords = ['ลูกค้า', 'guest', 'test', 'ไม่ระบุ', 'unknown', '-', '.', '...']
        if any(k in c.name.lower() for k in fake_keywords):
            report["potential_fakes"].append({"id": c.id, "name": c.name})

    # 3. ตรวจสอบเบอร์ซ้ำแต่ชื่อคนละแบบ (ถ้ายังหลุดหลงจากการ Merge)
    df = pd.read_sql_table('customers', engine)
    phone_counts = df.groupby('phone')['name'].nunique()
    mismatched_phones = phone_counts[phone_counts > 1].index.tolist()
    
    for phone in mismatched_phones:
        names = df[df['phone'] == phone]['name'].tolist()
        report["phone_mismatches"].append({"phone": phone, "names": names})

    return report
