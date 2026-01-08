from sqlalchemy.orm import Session
from sqlalchemy import func
from ..models import hotel as models

def consolidate_customers(db: Session):
    """รวมข้อมูลลูกค้าที่ซ้ำกัน (เบอร์โทร หรือ ชื่อ) ให้เป็น Profile เดียวกัน"""
    merged_total = 0
    
    # 1. รวมด้วยเบอร์โทรศัพท์ (High Confidence)
    phone_dups = db.query(models.Customer.phone).filter(models.Customer.phone != None).group_by(models.Customer.phone).having(func.count(models.Customer.id) > 1).all()
    for (phone,) in phone_dups:
        records = db.query(models.Customer).filter(models.Customer.phone == phone).order_by(models.Customer.id).all()
        merged_total += merge_records(db, records)

    # 2. รวมด้วยชื่อ (Medium Confidence - เฉพาะคนที่ไม่มีเบอร์ซ้ำไปแล้ว)
    name_dups = db.query(models.Customer.name).group_by(models.Customer.name).having(func.count(models.Customer.id) > 1).all()
    for (name,) in name_dups:
        records = db.query(models.Customer).filter(models.Customer.name == name).order_by(models.Customer.id).all()
        if len(records) > 1:
            merged_total += merge_records(db, records)
            
    db.commit()
    return merged_total

def merge_records(db: Session, records: list):
    """ฟังก์ชันกลางสำหรับรวม Records หลายใบเข้าหาใบแรก"""
    main_profile = records[0]
    to_delete = records[1:]
    merged_count = 0
    
    combined_behavior = main_profile.behavior_data or {}
    for other in to_delete:
        if isinstance(other.behavior_data, dict):
            combined_behavior.update(other.behavior_data)
        
        # ย้ายความสัมพันธ์ทั้งหมดมาที่ Main Profile
        db.query(models.Booking).filter(models.Booking.customer_id == other.id).update({models.Booking.customer_id: main_profile.id})
        db.query(models.MonthlyContract).filter(models.MonthlyContract.customer_id == other.id).update({models.MonthlyContract.customer_id: main_profile.id})
        
        db.delete(other)
        merged_count += 1
        
    main_profile.behavior_data = combined_behavior
    return merged_count
