import sqlite3
import pandas as pd
import os

DB_PATH = 'hotel.db'
EXPORT_DIR = 'erp_export_tagged'

def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)

def export_erp_with_universal_tags():
    conn = sqlite3.connect(DB_PATH)
    ensure_dir(EXPORT_DIR)
    
    print("Generating Universal ID Tags for all entities...")
    master_registry = []

    # ---------------------------------------------------------
    # MODULE 1: CRM (Customer) -> Tag Format: CUST-XXXXX
    # ---------------------------------------------------------
    print("Processing CRM Module...")
    df_customers = pd.read_sql_query("""
        SELECT 
            'CUST-' || printf('%05d', id) as Universal_Tag,
            id as _Ref_ID,
            name as Full_Name,
            phone as Mobile_No,
            customer_type as Segment
        FROM customers
    """, conn)
    
    # Save Module File
    df_customers.to_csv(f'{EXPORT_DIR}/M01_Customers_Tagged.csv', index=False, encoding='utf-8-sig')
    
    # Add to Master Registry
    for _, row in df_customers.iterrows():
        master_registry.append({
            "Universal_Tag": row['Universal_Tag'],
            "Entity_Type": "Customer",
            "Primary_Name": row['Full_Name'],
            "Secondary_Info": row['Mobile_No'],
            "Source_Module": "M01_CRM"
        })

    # ---------------------------------------------------------
    # MODULE 2: ASSET (Room) -> Tag Format: ROOM-XXXX
    # ---------------------------------------------------------
    print("Processing Asset Module...")
    df_rooms = pd.read_sql_query("""
        SELECT 
            'ROOM-' || room_number as Universal_Tag,
            id as _Ref_ID,
            room_number as Room_No,
            status as Current_Status,
            price_daily as Daily_Rate
        FROM rooms
    """, conn)
    
    df_rooms.to_csv(f'{EXPORT_DIR}/M02_Rooms_Tagged.csv', index=False, encoding='utf-8-sig')
    
    for _, row in df_rooms.iterrows():
        master_registry.append({
            "Universal_Tag": row['Universal_Tag'],
            "Entity_Type": "Room",
            "Primary_Name": f"Room {row['Room_No']}",
            "Secondary_Info": row['Current_Status'],
            "Source_Module": "M02_Asset"
        })

    # ---------------------------------------------------------
    # MODULE 3: HR (Staff) -> Tag Format: STAF-XXXX
    # ---------------------------------------------------------
    print("Processing HR Module...")
    df_staff = pd.read_sql_query("""
        SELECT 
            'STAF-' || printf('%03d', id) as Universal_Tag,
            id as _Ref_ID,
            name as Staff_Name,
            position as Position
        FROM staff
    """, conn)
    
    df_staff.to_csv(f'{EXPORT_DIR}/M03_Staff_Tagged.csv', index=False, encoding='utf-8-sig')
    
    for _, row in df_staff.iterrows():
        master_registry.append({
            "Universal_Tag": row['Universal_Tag'],
            "Entity_Type": "Staff",
            "Primary_Name": row['Staff_Name'],
            "Secondary_Info": row['Position'],
            "Source_Module": "M03_HR"
        })

    # ---------------------------------------------------------
    # MODULE 4: FINANCE (Transaction) -> Tag Format: TXN-XXXXX
    # ---------------------------------------------------------
    print("Processing Finance Module...")
    df_finance = pd.read_sql_query("""
        SELECT 
            'TXN-' || printf('%06d', id) as Universal_Tag,
            id as _Ref_ID,
            item_name as Description,
            amount as Amount,
            category as Type,
            date as Date
        FROM transactions
    """, conn)
    
    df_finance.to_csv(f'{EXPORT_DIR}/M04_Finance_Tagged.csv', index=False, encoding='utf-8-sig')
    
    for _, row in df_finance.iterrows():
        master_registry.append({
            "Universal_Tag": row['Universal_Tag'],
            "Entity_Type": "Transaction",
            "Primary_Name": row['Description'],
            "Secondary_Info": f"{row['Type']} ({row['Amount']})",
            "Source_Module": "M04_Finance"
        })

    # ---------------------------------------------------------
    # MASTER INDEX CREATION
    # ---------------------------------------------------------
    print("Creating Master Control Index...")
    df_master = pd.DataFrame(master_registry)
    df_master = df_master[['Universal_Tag', 'Entity_Type', 'Primary_Name', 'Secondary_Info', 'Source_Module']]
    df_master.sort_values(by=['Entity_Type', 'Universal_Tag'], inplace=True)
    
    df_master.to_csv(f'{EXPORT_DIR}/00_MASTER_ID_INDEX.csv', index=False, encoding='utf-8-sig')

    print(f"\nOperation Complete!")
    print(f"Total Unique Entities Tagged: {len(df_master)}")
    print(f"Files saved in: {EXPORT_DIR}")

if __name__ == "__main__":
    export_erp_with_universal_tags()
