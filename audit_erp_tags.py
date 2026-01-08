import pandas as pd
import os

EXPORT_DIR = 'erp_export_tagged'
REPORT_FILE = 'ERP_AUDIT_REPORT.txt'

def audit_data():
    print("Starting ERP Data Audit based on Universal Tags...")
    
    audit_results = []
    audit_results.append("==================================================")
    audit_results.append("           ERP SYSTEM DATA AUDIT REPORT           ")
    audit_results.append("==================================================")
    
    # ---------------------------------------------------------
    # 1. CUSTOMER AUDIT (M01)
    # ---------------------------------------------------------
    try:
        df_cust = pd.read_csv(f'{EXPORT_DIR}/M01_Customers_Tagged.csv')
        audit_results.append(f"\n[M01] CUSTOMER MODULE AUDIT (Total: {len(df_cust)})")
        audit_results.append("-" * 50)
        
        # Check 1: Missing Phone Numbers
        missing_phones = df_cust[df_cust['Mobile_No'].isna() | (df_cust['Mobile_No'] == '')]
        audit_results.append(f"-> Missing Phone Numbers: {len(missing_phones)} records")
        if len(missing_phones) > 0:
            audit_results.append("   Sample Tags: " + ", ".join(missing_phones['Universal_Tag'].head(5).tolist()))

        # Check 2: Potential Duplicates (Name)
        dup_names = df_cust[df_cust.duplicated(subset=['Full_Name'], keep=False)]
        audit_results.append(f"-> Duplicate Names found: {len(dup_names)} records (Needs Review)")
        
        # Check 3: Missing IDs (Primary Key check - should be none)
        missing_ids = df_cust[df_cust['Universal_Tag'].isna()]
        if len(missing_ids) > 0:
            audit_results.append("CRITICAL: Found {len(missing_ids)} records with NO TAG ID!")

    except Exception as e:
        audit_results.append(f"Error auditing M01: {e}")

    # ---------------------------------------------------------
    # 2. ASSET/ROOM AUDIT (M02)
    # ---------------------------------------------------------
    try:
        df_rooms = pd.read_csv(f'{EXPORT_DIR}/M02_Rooms_Tagged.csv')
        audit_results.append(f"\n[M02] ASSET/ROOM MODULE AUDIT (Total: {len(df_rooms)})")
        audit_results.append("-" * 50)
        
        # Check 1: Zero Price
        zero_price = df_rooms[df_rooms['Daily_Rate'] <= 0]
        audit_results.append(f"-> Rooms with 0 or Negative Price: {len(zero_price)}")
        if len(zero_price) > 0:
            audit_results.append("   Tags: " + ", ".join(zero_price['Universal_Tag'].head(5).tolist()))

        # Check 2: Status Check
        unknown_status = df_rooms[~df_rooms['Current_Status'].isin(['available', 'occupied', 'maintenance'])]
        if len(unknown_status) > 0:
            audit_results.append(f"-> Unknown Status Found: {len(unknown_status)} records")

    except Exception as e:
        audit_results.append(f"Error auditing M02: {e}")

    # ---------------------------------------------------------
    # 3. FINANCE AUDIT (M04)
    # ---------------------------------------------------------
    try:
        df_fin = pd.read_csv(f'{EXPORT_DIR}/M04_Finance_Tagged.csv')
        audit_results.append(f"\n[M04] FINANCE MODULE AUDIT (Total: {len(df_fin)})")
        audit_results.append("-" * 50)
        
        # Check 1: Zero Amount
        zero_amt = df_fin[df_fin['Amount'] <= 0]
        audit_results.append(f"-> Transactions with 0 Amount: {len(zero_amt)}")
        
        # Check 2: Missing Description
        missing_desc = df_fin[df_fin['Description'].isna() | (df_fin['Description'] == '')]
        audit_results.append(f"-> Missing Descriptions: {len(missing_desc)}")

    except Exception as e:
        audit_results.append(f"Error auditing M04: {e}")

    # ---------------------------------------------------------
    # 4. STAFF AUDIT (M03)
    # ---------------------------------------------------------
    try:
        df_staff = pd.read_csv(f'{EXPORT_DIR}/M03_Staff_Tagged.csv')
        audit_results.append(f"\n[M03] STAFF MODULE AUDIT (Total: {len(df_staff)})")
        audit_results.append("-" * 50)
        
        # Check 1: Missing Position
        missing_pos = df_staff[df_staff['Position'].isna()]
        audit_results.append(f"-> Staff without Position: {len(missing_pos)}")

    except Exception as e:
        audit_results.append(f"Error auditing M03: {e}")

    # ---------------------------------------------------------
    # SAVE REPORT
    # ---------------------------------------------------------
    with open(REPORT_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(audit_results))
    
    print(f"\nAudit Complete. Report saved to: {REPORT_FILE}")
    print("\n--- SUMMARY PREVIEW ---")
    # Print just the header lines for quick view
    for line in audit_results:
        if line.startswith("->") or line.startswith("["):
            print(line)

if __name__ == "__main__":
    audit_data()
