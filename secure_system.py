import shutil
import datetime
import os
import time

def auto_backup_loop(interval_hours=24):
    """รันระบบสำรองข้อมูลอัตโนมัติทุก X ชั่วโมง"""
    print(f"🛡️ Security System: Auto-Backup started (Every {interval_hours}h)")
    os.makedirs("backups", exist_ok=True)
    
    while True:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"backups/hotel_db_snapshot_{timestamp}.db"
        
        try:
            shutil.copy2("hotel.db", backup_name)
            # ลบไฟล์สำรองที่เก่ากว่า 7 วัน (Retention Policy)
            clean_old_backups(days=7)
            print(f"✅ Backup created: {backup_name}")
        except Exception as e:
            print(f"❌ Backup failed: {e}")
            
        time.sleep(interval_hours * 3600)

def clean_old_backups(days=7):
    now = time.time()
    for f in os.listdir("backups"):
        file_path = os.path.join("backups", f)
        if os.stat(file_path).st_mtime < now - (days * 86400):
            os.remove(file_path)

if __name__ == "__main__":
    auto_backup_loop()
