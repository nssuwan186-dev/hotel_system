import sqlite3
import pandas as pd
import os

DB_PATH = 'hotel_system/backend/hotel.db'
EXPORT_DIR = 'hotel_system/erp_export_tagged'
MASTER_INDEX_FILE = f'{EXPORT_DIR}/00_MASTER_ID_INDEX.csv'

def append_to_master(new_df):
    if os.path.exists(MASTER_INDEX_FILE):
        master_df = pd.read_csv(MASTER_INDEX_FILE)
        combined = pd.concat([master_df, new_df], ignore_index=True)
        # Remove duplicates just in case
        combined.drop_duplicates(subset=['Universal_Tag'], inplace=True)
        combined.sort_values(by=['Entity_Type', 'Universal_Tag'], inplace=True)
        combined.to_csv(MASTER_INDEX_FILE, index=False, encoding='utf-8-sig')
    else:
        new_df.to_csv(MASTER_INDEX_FILE, index=False, encoding='utf-8-sig')

def export_monthly_management():
    conn = sqlite3.connect(DB_PATH)
    
    # ---------------------------------------------------------
    # MODULE 6: CONTRACTS (Rental Agreements) -> Tag: CONT-XXXX
    # ---------------------------------------------------------
    print("Processing M06: Monthly Contracts...")
    
    # Join with Customers and Rooms to get readable names
    query_contracts = """
        SELECT 
            'CONT-' || printf('%05d', mc.id) as Universal_Tag,
            mc.id as _Ref_ID,
            c.name as Customer_Name,
            r.room_number as Room_No,
            mc.start_date as Start_Date,
            mc.monthly_rate as Agreed_Rate,
            mc.status as Contract_Status,
            'CUST-' || printf('%05d', c.id) as Ref_Cust_Tag,
            'ROOM-' || r.room_number as Ref_Room_Tag
        FROM monthly_contracts mc
        LEFT JOIN customers c ON mc.customer_id = c.id
        LEFT JOIN rooms r ON mc.room_id = r.id
    """
    df_contracts = pd.read_sql_query(query_contracts, conn)
    
    # Export M06 File
    df_contracts.to_csv(f'{EXPORT_DIR}/M06_Rental_Contracts_Tagged.csv', index=False, encoding='utf-8-sig')
    
    # Prepare Registry Data
    registry_contracts = df_contracts[['Universal_Tag', 'Customer_Name', 'Room_No']].copy()
    registry_contracts['Entity_Type'] = 'Contract'
    registry_contracts['Primary_Name'] = registry_contracts['Customer_Name']
    registry_contracts['Secondary_Info'] = 'Rents: ' + registry_contracts['Room_No'].astype(str)
    registry_contracts['Source_Module'] = 'M06_Rental'
    registry_contracts = registry_contracts[['Universal_Tag', 'Entity_Type', 'Primary_Name', 'Secondary_Info', 'Source_Module']]

    # ---------------------------------------------------------
    # MODULE 7: UTILITIES (Meter Readings) -> Tag: UTIL-XXXX
    # ---------------------------------------------------------
    print("Processing M07: Utility/Meter Readings...")
    
    query_meters = """
        SELECT 
            'UTIL-' || printf('%06d', mr.id) as Universal_Tag,
            mr.id as _Ref_ID,
            mr.reading_date as Read_Date,
            'CONT-' || printf('%05d', mr.contract_id) as Ref_Contract_Tag,
            mr.electricity_meter as Elec_Unit,
            mr.water_meter as Water_Unit,
            mr.total_cost as Bill_Amount
        FROM meter_readings mr
    """
    try:
        df_meters = pd.read_sql_query(query_meters, conn)
        if not df_meters.empty:
            df_meters.to_csv(f'{EXPORT_DIR}/M07_Utility_Readings_Tagged.csv', index=False, encoding='utf-8-sig')
            
            registry_meters = df_meters.copy()
            registry_meters['Entity_Type'] = 'Utility_Log'
            registry_meters['Primary_Name'] = 'Meter Log: ' + registry_meters['Read_Date'].astype(str)
            registry_meters['Secondary_Info'] = 'Bill: ' + registry_meters['Bill_Amount'].astype(str)
            registry_meters['Source_Module'] = 'M07_Utility'
            registry_meters = registry_meters[['Universal_Tag', 'Entity_Type', 'Primary_Name', 'Secondary_Info', 'Source_Module']]
            
            # Combine Registries
            final_registry = pd.concat([registry_contracts, registry_meters], ignore_index=True)
        else:
            final_registry = registry_contracts
            print("No meter readings found.")
            
    except Exception as e:
        print(f"Error reading meters (might be empty): {e}")
        final_registry = registry_contracts

    # Update Master Index
    print("Updating Master Index...")
    append_to_master(final_registry)
    
    print(f"Monthly Rental Management Exported. Total Contracts: {len(df_contracts)}")

if __name__ == "__main__":
    export_monthly_management()
