import os
import pandas as pd
import shutil
from datetime import datetime

def run(file_name, data_folder, archive_folder, insights_folder, log_path):

    # Define file path
    file_path = os.path.join(data_folder, file_name)

    # Check for duplicates
    if os.path.exists(log_path):
        log = pd.read_csv(log_path)
        if file_name in log["file_name"].values:
            print(f"⚠️ File '{file_name}' already ingested — have a nice day!")
            return  # skip ingestion if already logged
        else:
            print("✅ File not ingested before — proceed to next step.")
    else:
        print("📝 No log found — new log will be created.")

    # Validate schema
    orders = pd.read_csv(file_path)
    expected_cols = ['order_id', 'customer_id', 'product_id', 'quantity', 'order_date']
    actual_cols = list(orders.columns)

    schema_ok = expected_cols == actual_cols

    if not schema_ok:
        print("❌ Schema validation failed.")
        if set(expected_cols) != set(actual_cols):
            print(f"🔍 Columns mismatch.\n  Expected: {expected_cols}\n  Found:    {actual_cols}")
        else:
            print("🔁 Columns present but in the wrong order.")
        status = "Schema Failed"
        row_count = 0
    else:
        print("✅ Schema validation passed.")
        status = "Success"
        row_count = len(orders)

    # Save to insights
    order_date = pd.to_datetime(orders["order_date"].iloc[0])
    month_folder = f"{order_date.year}_{order_date.month:02}"
    output_folder = os.path.join(insights_folder, month_folder)
    os.makedirs(output_folder, exist_ok=True)

    output_path = os.path.join(output_folder, "orders_ingested.csv")
    orders.to_csv(output_path, index=False)
    print(f"📊 Saved orders data to: {output_path}")

    # Archive raw file
    os.makedirs(archive_folder, exist_ok=True)
    shutil.move(file_path, os.path.join(archive_folder, file_name))
    print(f"📦 Moved raw file to archive/{file_name}")

    # Log the outcome
    log_entry = pd.DataFrame([{
        "file_name": file_name,
        "status": status,
        "rows": row_count,
        "timestamp": datetime.now().replace(microsecond=0).isoformat()
    }])

    if os.path.exists(log_path):
        log = pd.read_csv(log_path)
        log = pd.concat([log, log_entry], ignore_index=True)
    else:
        log = log_entry

    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    log.to_csv(log_path, index=False)
    print(f"📝 Logged ingestion to {log_path}")

    return output_folder
