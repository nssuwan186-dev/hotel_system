import pandas as pd
import random
from datetime import datetime

CONFIG_DIR = 'hotel_system/MASTER_DATA_CONFIG'

def simulate_billing_calculation():
    print("==================================================")
    print("      BILLING SIMULATION TEST (Using Master Config)")
    print("==================================================")
    
    # 1. LOAD MASTER DATA (ดึงข้อมูลดิบจาก Config ห้ามพิมพ์เอง)
    try:
        master_services = pd.read_csv(f'{CONFIG_DIR}/MASTER_SERVICES.csv')
        master_assets = pd.read_csv(f'{CONFIG_DIR}/MASTER_ASSETS.csv')
        master_customers = pd.read_csv(f'{CONFIG_DIR}/MASTER_CUSTOMERS.csv')
        master_payment = pd.read_csv(f'{CONFIG_DIR}/MASTER_PAYMENT_METHODS.csv')
        master_expenses = pd.read_csv(f'{CONFIG_DIR}/MASTER_EXPENSE_CATS.csv')
    except Exception as e:
        print(f"Error loading config: {e}")
        return

    # -----------------------------------------------------------------
    # SCENARIO A: ออกบิลค่าเช่าห้องรายเดือน (Monthly Bill)
    # -----------------------------------------------------------------
    print("\n[SCENARIO A] Generating Monthly Bill for Customer 'Somchai'")
    
    # Step 1: Lookup Customer & Room (สมมติเลือกจาก Dropdown)
    # จำลองการเลือก Customer ID: CUST-00001
    cust_data = master_customers[master_customers['Customer_ID'] == 'CUST-00001'].iloc[0]
    # จำลองการเลือก Room: A101
    room_data = master_assets[master_assets['Asset_Name'] == 'A101'].iloc[0]
    
    # Step 2: Get Rates from Config
    rent_price = room_data['Std_Monthly_Price']
    elec_rate = master_services[master_services['Service_Code'] == 'SVC-ELEC']['Unit_Price'].values[0]
    water_rate = master_services[master_services['Service_Code'] == 'SVC-WATER']['Unit_Price'].values[0]
    
    # Step 3: Input Meter Readings (User Input)
    elec_units = 150 # ใช้ไป 150 หน่วย
    water_units = 20 # ใช้ไป 20 หน่วย
    
    # Step 4: Calculate
    total_elec = elec_units * elec_rate
    total_water = water_units * water_rate
    grand_total = rent_price + total_elec + total_water
    
    print(f"Bill To: {cust_data['Full_Name']} (ID: {cust_data['Customer_ID']})")
    print(f"Asset: {room_data['Asset_Name']} ({room_data['Asset_Type']})")
    print("-" * 30)
    print(f"1. Rent (Base):        {rent_price:,.2f}")
    print(f"2. Electricity ({elec_units} x {elec_rate}): {total_elec:,.2f}")
    print(f"3. Water ({water_units} x {water_rate}):      {total_water:,.2f}")
    print("-" * 30)
    print(f"TOTAL AMOUNT:          {grand_total:,.2f}")
    print("==================================================")

    # -----------------------------------------------------------------
    # SCENARIO B: บันทึกรายจ่าย (Expense Recording)
    # -----------------------------------------------------------------
    print("\n[SCENARIO B] Recording an Expense Transaction")
    
    # Step 1: Select Category from Master Config (ห้ามพิมพ์เอง)
    # สมมติเลือก 'อุปกรณ์ซ่อมแซมทั่วไป'
    selected_category = master_expenses[master_expenses['Name'] == 'อุปกรณ์ซ่อมแซมทั่วไป'].iloc[0]
    
    # Step 2: Select Payment Method
    # สมมติจ่ายด้วย 'เงินสด'
    selected_method = master_payment[master_payment['Method_ID'] == 'PMT-CASH'].iloc[0]
    
    amount = 450.00
    
    print(f"Recording Transaction...")
    print(f"Category: {selected_category['Name']} (Code: {selected_category['Category_ID']})")
    print(f"GL Group: {selected_category['Group']}")
    print(f"Amount:   {amount:,.2f}")
    print(f"Paid By:  {selected_method['Name']} -> Deduction from '{selected_method['Bank_Account']}'")
    print("Status:   Recorded successfully.")

if __name__ == "__main__":
    simulate_billing_calculation()
