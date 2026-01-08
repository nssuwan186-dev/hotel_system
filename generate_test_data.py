from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import hotel as models
import datetime

def seed_data():
    db = SessionLocal()
    # 1. สร้างห้องพักตัวอย่าง
    rooms = [
        models.Room(room_number="101", status="available", price_daily=500, price_monthly=4500),
        models.Room(room_number="102", status="occupied", price_daily=500, price_monthly=4500),
        models.Room(room_number="H01", status="available", price_daily=1200, price_monthly=12000),
    ]
    for r in rooms:
        if not db.query(models.Room).filter(models.Room.room_number == r.room_number).first():
            db.add(r)

    # 2. สร้างลูกค้าตัวอย่าง
    customers = [
        models.Customer(name="สมชาย ใจดี", phone="0812345678", customer_type="VIP"),
        models.Customer(name="สมหญิง รักสะอาด", phone="0898765432", customer_type="regular"),
    ]
    for c in customers:
        if not db.query(models.Customer).filter(models.Customer.phone == c.phone).first():
            db.add(c)
    
    db.commit()

    # 3. สร้างธุรกรรมการเงินตัวอย่าง
    cust1 = db.query(models.Customer).first()
    txns = [
        models.Transaction(date=datetime.date.today(), category="Income", item_name="ค่าห้อง 102", amount=4500, remark="เงินสด"),
        models.Transaction(date=datetime.date.today(), category="Expense", item_name="ค่าน้ำประปา", amount=1200, remark="บิลเดือน ม.ค."),
    ]
    for t in txns:
        db.add(t)

    db.commit()
    print("✅ Seed data created successfully!")
    db.close()

if __name__ == "__main__":
    seed_data()
