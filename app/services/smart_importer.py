import os
import pandas as pd
from sqlalchemy.orm import Session
from ..database import SessionLocal, engine
from ..models import hotel as models
import datetime

def smart_import_customer(db: Session, name: str, phone: str = None, id_card: str = None, company_data: dict = None):
    """ฟังก์ชันหลักในการนำเข้าและอัปเดตข้อมูลลูกค้า (Self-Cleaning)"""
    
    # 1. จัดการข้อมูลบริษัท (ถ้ามี)
    db_company = None
    if company_data and company_data.get('tax_id'):
        db_company = db.query(models.Company).filter(models.Company.tax_id == company_data['tax_id']).first()
        if not db_company:
            db_company = models.Company(**company_data)
            db.add(db_company)
            db.commit()
            db.refresh(db_company)

    # 2. ค้นหาลูกค้าเดิม (จากเบอร์โทร หรือ เลขบัตรประชาชน)
    customer = None
    if phone:
        customer = db.query(models.Customer).filter(models.Customer.phone == phone).first()
    if not customer and id_card:
        customer = db.query(models.Customer).filter(models.Customer.id_card == id_card).first()

    if customer:
        # --- ตรรกะการอัปเดตข้อมูล (Enrichment) ---
        
        # อัปเดตชื่อถ้าชื่อใหม่ยาวกว่า (มีนามสกุล)
        if len(name) > len(customer.name):
            customer.name = name
            
        # อัปเดตบริษัทถ้ายังไม่มี
        if db_company:
            customer.company_id = db_company.id
            
        # อัปเดตเลขบัตรประชาชนถ้ายังไม่มี
        if id_card and not customer.id_card:
            customer.id_card = id_card
            
        db.commit()
        return customer, "updated"
    else:
        # สร้างลูกค้าใหม่
        new_customer = models.Customer(
            name=name,
            phone=phone,
            id_card=id_card,
            company_id=db_company.id if db_company else None,
            customer_type="corporate" if db_company else "regular"
        )
        db.add(new_customer)
        db.commit()
        db.refresh(new_customer)
        return new_customer, "created"
