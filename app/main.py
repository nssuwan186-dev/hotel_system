from fastapi import FastAPI, Depends, Query
from .api import rooms, customers, finance
from .database import engine, get_db
from .models import hotel as models
from sqlalchemy.orm import Session
from .services import migrator, consolidator, global_orchestrator

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Enterprise Hotel ERP System")

# Include Routers
app.include_router(rooms.router)
app.include_router(customers.router)
app.include_router(finance.router)

@app.get("/")
def root():
    return {
        "status": "Operational",
        "system_name": "Hotel ERP Master Control",
        "endpoints": {
            "ID_Control_Center": "/id-registry",
            "Full_Orchestration": "/orchestrate",
            "API_Docs": "/docs",
            "Migration_Trigger": "/migrate",
            "Data_Cleanup": "/consolidate"
        }
    }

@app.post("/orchestrate")
def run_full_orchestration(db: Session = Depends(get_db)):
    """สั่งรันระบบจัดการข้อมูลครบวงจร (Backup + Migrate + Consolidate + Export)"""
    return global_orchestrator.run_full_system_maintenance(db)

@app.get("/id-registry")
def get_id_registry(db: Session = Depends(get_db), limit: int = 100, offset: int = 0):
    """หน้าพิเศษสำหรับตรวจสอบและควบคุม ID Tags ทั้งหมดในองค์กร"""
    query = text("SELECT * FROM view_id_control_center LIMIT :limit OFFSET :offset")
    result = db.execute(query, {"limit": limit, "offset": offset}).fetchall()
    
    registry = []
    for row in result:
        registry.append({
            "type": row[0],
            "internal_id": row[1],
            "tag": row[2],
            "name": row[3],
            "details": row[4]
        })
    return {
        "total_showing": len(registry),
        "data": registry,
        "note": "Use these Tags for cross-referencing between departments"
    }

@app.post("/consolidate")
def cleanup_data(db: Session = Depends(get_db)):
    merged = consolidator.consolidate_customers(db)
    return {"message": "Cleanup complete", "merged_profiles": merged}

@app.post("/migrate")
def run_migration(db: Session = Depends(get_db)):
    # รันทุก Importer
    from .services import hr_importer, monthly_importer
    report = {
        "general": migrator.scan_and_migrate(db),
        "hr": hr_importer.import_staff_from_2024(db),
        "monthly": monthly_importer.deep_import_monthly(db)
    }
    return report