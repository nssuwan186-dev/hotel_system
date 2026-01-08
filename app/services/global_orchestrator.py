from sqlalchemy.orm import Session
from . import migrator, consolidator, hr_importer, monthly_importer
import shutil
import datetime
import os

def run_full_system_maintenance(db: Session):
    """รันระบบซ่อมบำรุงและจัดการข้อมูลแบบครบวงจร"""
    report = {
        "timestamp": datetime.datetime.now().isoformat(),
        "steps": []
    }

    # Step 1: Backup Database (Safety First)
    backup_file = f"backups/hotel_backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    os.makedirs("backups", exist_ok=True)
    shutil.copy2("hotel.db", backup_file)
    report["steps"].append({"step": "Backup", "status": "Success", "file": backup_file})

    # Step 2: Migrate New Data
    migration_report = migrator.scan_and_migrate(db)
    report["steps"].append({"step": "Migration", "status": "Success", "details": migration_report})

    # Step 3: Consolidate Duplicates
    merged_count = consolidator.consolidate_customers(db)
    report["steps"].append({"step": "Consolidation", "status": "Success", "merged_profiles": merged_count})

    # Step 4: Refresh Universal Tags (Trigger Export)
    # เราจะรันคำสั่ง Shell เพื่อรันสคริปต์ Export ที่เราแก้ไว้แล้ว
    os.system("python3 export_erp_with_tags.py")
    report["steps"].append({"step": "Tag_Refresh", "status": "Success"})

    return report