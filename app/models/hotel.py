from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, DateTime, Boolean, JSON
from sqlalchemy.orm import relationship
from ..database import Base
import datetime

class Company(Base):
    __tablename__ = "companies"
    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, index=True, unique=True)
    tax_id = Column(String, index=True, unique=True)
    address = Column(String)
    contact_person = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    customers = relationship("Customer", back_populates="company")

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)
    name = Column(String, index=True)
    id_card = Column(String, unique=True, index=True, nullable=True)
    phone = Column(String, unique=True, index=True)
    email = Column(String, nullable=True)
    address = Column(String, nullable=True)
    customer_type = Column(String, default="regular") 
    loyalty_points = Column(Integer, default=0)
    behavior_data = Column(JSON, default={}) 
    bookings = relationship("Booking", back_populates="customer")
    company = relationship("Company", back_populates="customers")
    contracts = relationship("MonthlyContract", back_populates="customer")

class MonthlyContract(Base):
    __tablename__ = "monthly_contracts"
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    room_id = Column(Integer, ForeignKey("rooms.id"))
    start_date = Column(Date)
    end_date = Column(Date, nullable=True)
    deposit_amount = Column(Float, default=0.0)
    monthly_rate = Column(Float)
    status = Column(String, default="active") # active, closed
    customer = relationship("Customer", back_populates="contracts")
    readings = relationship("MeterReading", back_populates="contract")

class MeterReading(Base):
    __tablename__ = "meter_readings"
    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("monthly_contracts.id"))
    reading_date = Column(Date, default=datetime.date.today)
    electricity_meter = Column(Float)
    water_meter = Column(Float)
    total_cost = Column(Float, nullable=True)
    contract = relationship("MonthlyContract", back_populates="readings")

class Room(Base):
    __tablename__ = "rooms"
    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String, unique=True, index=True)
    status = Column(String, default="available") 
    price_daily = Column(Float, default=500.0)
    price_monthly = Column(Float, default=4000.0)

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"))
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True) 
    guest_name = Column(String)
    check_in = Column(Date)
    check_out = Column(Date)
    booking_type = Column(String) 
    status = Column(String, default="active")
    room = relationship("Room")
    customer = relationship("Customer", back_populates="bookings")

class Staff(Base):
    __tablename__ = "staff"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    position = Column(String)
    salary_base = Column(Float)
    hire_date = Column(Date, default=datetime.date.today)

class Inventory(Base):
    __tablename__ = "inventory"
    id = Column(Integer, primary_key=True, index=True)
    item_name = Column(String, unique=True)
    category = Column(String) 
    quantity = Column(Integer, default=0)
    unit = Column(String) 
    min_stock = Column(Integer, default=5)

class Maintenance(Base):
    __tablename__ = "maintenance"
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"))
    issue_description = Column(String)
    reported_date = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String, default="pending") 
    cost = Column(Float, default=0.0)

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, default=datetime.date.today)
    category = Column(String) 
    item_name = Column(String)
    amount = Column(Float)
    reference_id = Column(String, nullable=True) 
    remark = Column(String, nullable=True)
