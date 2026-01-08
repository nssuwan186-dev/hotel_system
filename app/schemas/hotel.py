from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import date

class RoomBase(BaseModel):
    room_number: str
    status: str = "available"
    price_daily: float = 500.0
    price_monthly: float = 4000.0

class RoomCreate(RoomBase):
    pass

class Room(RoomBase):
    id: int
    class Config:
        from_attributes = True

class CustomerBase(BaseModel):
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    behavior_data: Dict[str, Any] = {}

class CustomerCreate(CustomerBase):
    pass

class Customer(CustomerBase):
    id: int
    class Config:
        from_attributes = True

class BookingBase(BaseModel):
    room_id: int
    customer_id: Optional[int] = None
    guest_name: str
    check_in: date
    check_out: date
    booking_type: str
    status: str = "active"

class BookingCreate(BookingBase):
    pass

class TransactionBase(BaseModel):
    date: date
    category: str
    item_name: str
    amount: float
    remark: Optional[str] = None

class Transaction(TransactionBase):
    id: int
    class Config:
        from_attributes = True
