from app.database import SessionLocal
from app.services import consolidator
import time

def start_cleansing():
    print("🚀 Starting Data Cleansing & Consolidation...")
    db = SessionLocal()
    start_time = time.time()
    
    try:
        merged_count = consolidator.consolidate_customers(db)
        duration = time.time() - start_time
        print(f"✅ Consolidation Complete!")
        print(f"📊 Total Profiles Merged: {merged_count}")
        print(f"⏱️ Time Taken: {duration:.2f} seconds")
    except Exception as e:
        print(f"❌ Error during cleansing: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    start_cleansing()
