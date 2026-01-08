import pandas as pd
import os

class CentralConfigManager:
    """
    CENTRAL DATA HUB
    หน้าที่: เป็นศูนย์กลางเดียวในการจ่ายข้อมูล Master Data ให้ทั้งระบบ
    กฎเหล็ก: ห้าม Module อื่นอ่านไฟล์ CSV เอง ต้องขอผ่าน Class นี้เท่านั้น
    """
    
    def __init__(self, config_dir='hotel_system/MASTER_DATA_CONFIG'):
        self.config_dir = config_dir
        self.assets = None
        self.customers = None
        self.services = None
        self.expenses = None
        self.payments = None
        self._load_all_configs()

    def _load_all_configs(self):
        """โหลดข้อมูลดิบทั้งหมดเข้าสู่หน่วยความจำ"""
        try:
            self.assets = pd.read_csv(f'{self.config_dir}/MASTER_ASSETS.csv')
            self.customers = pd.read_csv(f'{self.config_dir}/MASTER_CUSTOMERS.csv')
            self.services = pd.read_csv(f'{self.config_dir}/MASTER_SERVICES.csv')
            self.expenses = pd.read_csv(f'{self.config_dir}/MASTER_EXPENSE_CATS.csv')
            self.payments = pd.read_csv(f'{self.config_dir}/MASTER_PAYMENT_METHODS.csv')
            print(f"[Central Hub] Loaded Master Data Successfully.")
        except Exception as e:
            print(f"[Central Hub] CRITICAL ERROR: Could not load config files. {e}")

    # ==========================================================
    # 1. ส่วนให้บริการข้อมูลทรัพย์สิน (Asset Service)
    # ==========================================================
    def get_asset_info(self, room_or_house_name):
        """ขอข้อมูลห้อง/บ้าน (ราคา, ประเภท)"""
        if self.assets is None: return None
        result = self.assets[self.assets['Asset_Name'] == str(room_or_house_name)]
        if not result.empty:
            return result.iloc[0].to_dict()
        return None

    def get_all_room_numbers(self):
        """ดึงรายชื่อห้องทั้งหมดไปทำ Dropdown"""
        if self.assets is None: return []
        return self.assets['Asset_Name'].tolist()

    # ==========================================================
    # 2. ส่วนให้บริการข้อมูลลูกค้า (Customer Service)
    # ==========================================================
    def get_customer_by_id(self, cust_id):
        """ค้นหาลูกค้าจาก ID (CUST-XXXXX)"""
        if self.customers is None: return None
        result = self.customers[self.customers['Customer_ID'] == cust_id]
        if not result.empty:
            return result.iloc[0].to_dict()
        return None

    def find_customer_by_phone(self, phone_number):
        """ค้นหาลูกค้าจากเบอร์โทร (เพื่อหา ID)"""
        if self.customers is None: return None
        # Clean phone number logic could go here
        result = self.customers[self.customers['Mobile_No'] == str(phone_number)]
        if not result.empty:
            return result.iloc[0].to_dict()
        return None

    # ==========================================================
    # 3. ส่วนคำนวณราคาและบริการ (Pricing Service)
    # ==========================================================
    def get_service_rate(self, service_code):
        """ดึงราคากลาง (ค่าน้ำ/ค่าไฟ/ค่าปรับ)"""
        if self.services is None: return 0.0
        result = self.services[self.services['Service_Code'] == service_code]
        if not result.empty:
            return float(result.iloc[0]['Unit_Price'])
        return 0.0

    # ==========================================================
    # 4. ส่วนตรวจสอบบัญชี (Accounting Validator)
    # ==========================================================
    def validate_expense_category(self, cat_id):
        """ตรวจสอบว่ารหัสค่าใช้จ่ายนี้มีจริงหรือไม่"""
        if self.expenses is None: return False
        return not self.expenses[self.expenses['Category_ID'] == cat_id].empty

    def get_payment_method_info(self, method_id):
        """ดึงข้อมูลช่องทางชำระเงิน"""
        if self.payments is None: return None
        result = self.payments[self.payments['Method_ID'] == method_id]
        if not result.empty:
            return result.iloc[0].to_dict()
        return None

# Singleton Instance (เพื่อให้เรียกใช้ได้เลยไม่ต้อง New ใหม่ทุกรอบ)
hub = CentralConfigManager()
