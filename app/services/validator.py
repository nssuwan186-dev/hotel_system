import pandas as pd
from sqlalchemy.orm import Session
from ..database import engine
from ..models import hotel as models

def run_data_expectations(db: Session):
    report = {
        "status": "success",
        "checks": [],
        "recommendations": []
    }

    # 1. ตรวจสอบตาราง Customers
    customers_df = pd.read_sql_table('customers', engine)
    
    # Check: Phone uniqueness
    if customers_df['phone'].duplicated().any():
        report["checks"].append({
            "table": "customers",
            "test": "Uniqueness of Phone",
            "status": "warning",
            "message": f"Found {customers_df['phone'].duplicated().sum()} duplicate phone numbers."
        })
    
    # Check: Missing Names
    missing_names = customers_df['name'].isna().sum()
    if missing_names > 0:
        report["checks"].append({
            "table": "customers",
            "test": "Name Presence",
            "status": "failed",
            "message": f"Found {missing_names} records without names."
        })

    # 2. ตรวจสอบตาราง Transactions (Finance)
    finance_df = pd.read_sql_table('transactions', engine)
    
    # Check: Category Validity
    valid_categories = ['Income', 'Expense', 'Salary', 'Maintenance']
    invalid_cats = finance_df[~finance_df['category'].isin(valid_categories)]
    if not invalid_cats.empty:
        report["checks"].append({
            "table": "transactions",
            "test": "Valid Categories",
            "status": "failed",
            "message": f"Invalid categories found: {invalid_cats['category'].unique().tolist()}"
        })

    # Check: Negative amounts in wrong categories
    if (finance_df['amount'] < 0).any():
        report["recommendations"].append("Found negative amounts. System should normalize to absolute values with proper Category tags.")

    return report
