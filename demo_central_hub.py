from central_config_manager import hub

def demonstrate_central_usage():
    print(">>> DEMO: Other systems asking data from 'Central Hub' <<<")
    
    # 1. จำลอง: พนักงานต้อนรับรับลูกค้า (Front Desk)
    print("\n[Front Desk System]")
    phone = "0812345678" # สมมติลูกค้าเดินมาบอกเบอร์
    customer = hub.find_customer_by_phone(phone)
    
    if customer:
        print(f"Found Customer: {customer['Full_Name']} (ID: {customer['Customer_ID']})")
        print(f"Status: {customer['Profile_Status']}")
        # ไม่ต้องพิมพ์ชื่อเอง ดึงจาก Hub เลย
    else:
        print("Customer not found in Master DB.")

    # 2. จำลอง: ระบบคำนวณบิลสิ้นเดือน (Billing System)
    print("\n[Billing System]")
    room_no = "A101"
    room_info = hub.get_asset_info(room_no)
    
    if room_info:
        # ขอราคาน้ำ-ไฟ จาก Hub (ห้าม Hardcode เอง)
        elec_rate = hub.get_service_rate('SVC-ELEC') 
        water_rate = hub.get_service_rate('SVC-WATER')
        
        print(f"Calculating Bill for {room_info['Asset_Name']} ({room_info['Asset_Type']})")
        print(f"- Base Rent: {room_info['Std_Monthly_Price']:,.2f}")
        print(f"- Elec Rate: {elec_rate} per unit (Fetched from Hub)")
        print(f"- Water Rate: {water_rate} per unit (Fetched from Hub)")
    else:
        print("Invalid Room Number")

if __name__ == "__main__":
    demonstrate_central_usage()
