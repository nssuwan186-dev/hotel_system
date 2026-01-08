from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import hotel as models
from ..schemas import hotel as schemas
from typing import List

router = APIRouter(prefix="/finance", tags=["Finance"])

@router.get("/transactions", response_model=List[schemas.Transaction])
def get_transactions(db: Session = Depends(get_db)):
    return db.query(models.Transaction).all()

import os

@router.get("/summary")
def get_finance_summary(db: Session = Depends(get_db)):
    income = db.query(models.func.sum(models.Transaction.amount)).filter(models.Transaction.category == 'Income').scalar() or 0
    expense = db.query(models.func.sum(models.Transaction.amount)).filter(models.Transaction.category == 'Expense').scalar() or 0
    
    # ERP Logic: Calculate Taxes and Service Charges from Env
    vat_rate = float(os.getenv("VAT_RATE", 0.07))
    service_charge_rate = float(os.getenv("SERVICE_CHARGE_RATE", 0.10))
    
    vat_amount = income * vat_rate
    service_charge = income * service_charge_rate
    net_profit = income - expense - vat_amount
    
    return {
        "gross_income": income,
        "total_expense": expense,
        "tax_analysis": {
            "vat_7_percent": round(vat_amount, 2),
            "est_withholding_tax": round(income * 0.03, 2) # ภาษีหัก ณ ที่จ่าย 3%
        },
        "service_charge": round(service_charge, 2),
        "net_profit_after_tax": round(net_profit, 2),
        "status": "Healthy" if net_profit > 0 else "Needs Review"
    }
