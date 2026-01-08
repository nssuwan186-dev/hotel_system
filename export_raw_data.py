import sqlite3
import pandas as pd
import json

DB_PATH = 'hotel_system/backend/hotel.db'
OUTPUT_FILE = 'consolidated_raw_data.csv'

def fetch_data():
    conn = sqlite3.connect(DB_PATH)
    all_data = []

    # 1. Customers
    try:
        df_cust = pd.read_sql_query("SELECT * FROM customers", conn)
        for _, row in df_cust.iterrows():
            all_data.append({
                "Group_Category": "Customer",
                "Internal_ID": row.get('id'),
                "Main_Identifier": row.get('name'),
                "Secondary_Identifier": row.get('phone'),
                "Status_Type": row.get('customer_type'),
                "Value_Amount": row.get('loyalty_points'),
                "Details_1": row.get('email'),
                "Details_2": row.get('address'),
                "Raw_Data": json.dumps(row.to_dict(), default=str, ensure_ascii=False)
            })
    except Exception as e:
        print(f"Error reading customers: {e}")

    # 2. Rooms
    try:
        df_rooms = pd.read_sql_query("SELECT * FROM rooms", conn)
        for _, row in df_rooms.iterrows():
            price_info = f"Daily: {row.get('price_daily')}, Monthly: {row.get('price_monthly')}"
            all_data.append({
                "Group_Category": "Room",
                "Internal_ID": row.get('id'),
                "Main_Identifier": str(row.get('room_number')),
                "Secondary_Identifier": price_info,
                "Status_Type": row.get('status'),
                "Value_Amount": row.get('price_daily'),
                "Details_1": "",
                "Details_2": "",
                "Raw_Data": json.dumps(row.to_dict(), default=str, ensure_ascii=False)
            })
    except Exception as e:
        print(f"Error reading rooms: {e}")

    # 3. Staff
    try:
        df_staff = pd.read_sql_query("SELECT * FROM staff", conn)
        for _, row in df_staff.iterrows():
            all_data.append({
                "Group_Category": "Staff",
                "Internal_ID": row.get('id'),
                "Main_Identifier": row.get('name'),
                "Secondary_Identifier": row.get('position'),
                "Status_Type": "Active", # Assuming active if in DB
                "Value_Amount": row.get('salary_base'),
                "Details_1": f"Hired: {row.get('hire_date')}",
                "Details_2": "",
                "Raw_Data": json.dumps(row.to_dict(), default=str, ensure_ascii=False)
            })
    except Exception as e:
        print(f"Error reading staff: {e}")

    # 4. Transactions
    try:
        df_trans = pd.read_sql_query("SELECT * FROM transactions", conn)
        for _, row in df_trans.iterrows():
            all_data.append({
                "Group_Category": "Transaction",
                "Internal_ID": row.get('id'),
                "Main_Identifier": row.get('item_name'),
                "Secondary_Identifier": row.get('remark'),
                "Status_Type": row.get('category'), # Income/Expense
                "Value_Amount": row.get('amount'),
                "Details_1": f"Date: {row.get('date')}",
                "Details_2": row.get('reference_id'),
                "Raw_Data": json.dumps(row.to_dict(), default=str, ensure_ascii=False)
            })
    except Exception as e:
        print(f"Error reading transactions: {e}")

    # 5. Companies
    try:
        df_comp = pd.read_sql_query("SELECT * FROM companies", conn)
        for _, row in df_comp.iterrows():
            all_data.append({
                "Group_Category": "Company",
                "Internal_ID": row.get('id'),
                "Main_Identifier": row.get('company_name'),
                "Secondary_Identifier": row.get('contact_person'),
                "Status_Type": row.get('tax_id'),
                "Value_Amount": 0,
                "Details_1": row.get('phone'),
                "Details_2": row.get('address'),
                "Raw_Data": json.dumps(row.to_dict(), default=str, ensure_ascii=False)
            })
    except Exception as e:
        print(f"Error reading companies: {e}")

    # Create DataFrame and Export
    final_df = pd.DataFrame(all_data)
    
    # Sort for easier checking: Category first, then Identifier
    if not final_df.empty:
        final_df = final_df.sort_values(by=['Group_Category', 'Main_Identifier'])
    
    final_df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    print(f"Successfully exported {len(final_df)} records to {OUTPUT_FILE}")
    
    # Generate a brief summary
    summary = final_df.groupby('Group_Category').size()
    print("\nSummary of Exported Data:")
    print(summary)

if __name__ == "__main__":
    fetch_data()
