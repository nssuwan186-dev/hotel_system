import pandas as pd
import os

CONFIG_DIR = 'hotel_system/MASTER_DATA_CONFIG'

def add_expense_and_payment_config():
    print("Adding Expense Categories and Payment Methods to Config...")
    
    # 1. MASTER EXPENSE CATEGORIES (หมวดหมู่รายจ่ายมาตรฐาน)
    # ใช้สำหรับ Dropdown เวลาบันทึกรายจ่าย ห้ามพิมพ์เองมั่วๆ
    expense_categories = [
        {'Category_ID': 'EXP-OPR-001', 'Group': 'Operating', 'Name': 'ค่าไฟฟ้าส่วนกลาง', 'Default_GL_Code': '50100'},
        {'Category_ID': 'EXP-OPR-002', 'Group': 'Operating', 'Name': 'ค่าน้ำประปาส่วนกลาง', 'Default_GL_Code': '50200'},
        {'Category_ID': 'EXP-MNT-001', 'Group': 'Maintenance', 'Name': 'อุปกรณ์ซ่อมแซมทั่วไป', 'Default_GL_Code': '50300'},
        {'Category_ID': 'EXP-MNT-002', 'Group': 'Maintenance', 'Name': 'ค่าแรงช่างภายนอก', 'Default_GL_Code': '50301'},
        {'Category_ID': 'EXP-MKT-001', 'Group': 'Marketing', 'Name': 'ค่าโฆษณาออนไลน์', 'Default_GL_Code': '50400'},
        {'Category_ID': 'EXP-HR-001',  'Group': 'HR', 'Name': 'เงินเดือนพนักงาน', 'Default_GL_Code': '50500'},
        {'Category_ID': 'EXP-HR-002',  'Group': 'HR', 'Name': 'สวัสดิการ/เบี้ยขยัน', 'Default_GL_Code': '50501'},
        {'Category_ID': 'EXP-TAX-001', 'Group': 'Tax', 'Name': 'ภาษีป้าย/ภาษีที่ดิน', 'Default_GL_Code': '50600'},
    ]
    df_expense = pd.DataFrame(expense_categories)
    df_expense.to_csv(f'{CONFIG_DIR}/MASTER_EXPENSE_CATS.csv', index=False, encoding='utf-8-sig')
    
    # 2. MASTER PAYMENT METHODS (ช่องทางการชำระเงิน)
    # ใช้ระบุว่าเงินเข้า/ออกทางไหน เพื่อกระทบยอดธนาคาร (Reconcile)
    payment_methods = [
        {'Method_ID': 'PMT-CASH', 'Name': 'เงินสด (Cash)', 'Bank_Account': 'Cash Box'},
        {'Method_ID': 'PMT-TRF-KBANK', 'Name': 'โอนเงิน (KBANK)', 'Bank_Account': 'KBANK-123-4-56789-0'},
        {'Method_ID': 'PMT-TRF-SCB', 'Name': 'โอนเงิน (SCB)', 'Bank_Account': 'SCB-987-6-54321-0'},
        {'Method_ID': 'PMT-QR', 'Name': 'สแกนจ่าย (PromptPay)', 'Bank_Account': 'PromptPay-Any'},
        {'Method_ID': 'PMT-CARD', 'Name': 'บัตรเครดิต (Credit Card)', 'Bank_Account': 'Merchant-Gateway'},
    ]
    df_payment = pd.DataFrame(payment_methods)
    df_payment.to_csv(f'{CONFIG_DIR}/MASTER_PAYMENT_METHODS.csv', index=False, encoding='utf-8-sig')

    print(f"Added 2 new master files to {CONFIG_DIR}:")
    print("- MASTER_EXPENSE_CATS.csv")
    print("- MASTER_PAYMENT_METHODS.csv")

if __name__ == "__main__":
    add_expense_and_payment_config()
