import pandas as pd
import os

OUTPUT_DIR = 'hotel_system/READY_TO_USE_ERP'

def generate_system_config():
    print("Generating: 5_ข้อมูลบริษัทและการตั้งค่า.csv ...")
    
    # 1. ข้อมูลบริษัท (Company Identity)
    company_data = [
        {'Key': 'Company_Name_TH', 'Value': 'วิภัทร อพาร์ทเมนท์ แอนด์ โฮเทล', 'Description': 'ชื่อภาษาไทยสำหรับหัวบิล'},
        {'Key': 'Company_Name_EN', 'Value': 'Vipat Apartment & Hotel', 'Description': 'ชื่อภาษาอังกฤษ'},
        {'Key': 'Address_Line1', 'Value': '123 ถ.สุขุมวิท ต.ปากน้ำ', 'Description': 'ที่อยู่บรรทัด 1'},
        {'Key': 'Address_Line2', 'Value': 'อ.เมือง จ.สมุทรปราการ 10270', 'Description': 'ที่อยู่บรรทัด 2'},
        {'Key': 'Tax_ID', 'Value': '0-1234-56789-00-1', 'Description': 'เลขประจำตัวผู้เสียภาษี'},
        {'Key': 'Phone_Main', 'Value': '02-123-4567', 'Description': 'เบอร์โทรศัพท์หลัก'},
        {'Key': 'Mobile_Contact', 'Value': '081-987-6543', 'Description': 'เบอร์มือถือติดต่อฉุกเฉิน'},
        {'Key': 'Bank_Account_Name', 'Value': 'บจก. วิภัทร โฮลดิ้ง', 'Description': 'ชื่อบัญชีธนาคาร'},
        {'Key': 'Bank_Account_No', 'Value': '123-4-56789-0', 'Description': 'เลขที่บัญชี (KBANK)'}
    ]

    # 2. การตั้งค่าระบบ (System Rules) - ดึงจากที่เคยคุยกันไว้
    system_rules = [
        {'Key': 'Rate_Electricity', 'Value': '7.00', 'Description': 'ค่าไฟ (บาท/หน่วย)'},
        {'Key': 'Rate_Water', 'Value': '18.00', 'Description': 'ค่าน้ำ (บาท/หน่วย)'},
        {'Key': 'Rate_Cleaning', 'Value': '300.00', 'Description': 'ค่าทำความสะอาด (บาท/ครั้ง)'},
        {'Key': 'Rate_Internet', 'Value': '200.00', 'Description': 'ค่าเน็ตรายเดือน (บาท/เดือน)'},
        {'Key': 'Fine_Late_Payment', 'Value': '100.00', 'Description': 'ค่าปรับจ่ายล่าช้า (บาท/วัน)'},
        {'Key': 'Vat_Rate', 'Value': '0.07', 'Description': 'อัตราภาษีมูลค่าเพิ่ม (7%)'},
        {'Key': 'Payment_Due_Date', 'Value': '5', 'Description': 'ต้องชำระภายในวันที่ 5 ของเดือน'}
    ]

    # รวมข้อมูลทั้งสองส่วน
    full_config = company_data + system_rules
    
    df_config = pd.DataFrame(full_config)
    
    # Export
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    df_config.to_csv(f'{OUTPUT_DIR}/5_ข้อมูลบริษัทและการตั้งค่า.csv', index=False, encoding='utf-8-sig')
    print("✅ Configuration file created successfully.")

if __name__ == "__main__":
    generate_system_config()
