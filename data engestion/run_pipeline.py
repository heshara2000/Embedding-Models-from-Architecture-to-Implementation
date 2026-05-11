# 🚀 run_pipeline.py

import os
# TODO: Import the pipeline stages
from ____ import ___, ___, ___

# 📁 Define folders and paths
data_folder = "data"
archive_folder = os.path.join(data_folder, "archive")
insights_folder = "insights"
logs_folder = "logs"
pipeline_folder = "pipeline"

products_path = os.path.join(data_folder, "products.csv")
customers_path = os.path.join(data_folder, "customers.csv")
log_path = os.path.join(logs_folder, "ingest_log.csv")


# 🧩 Run the full pipeline for one file
def run_pipeline():
    # Step 1: Find a new orders file to process
    files = os.listdir(data_folder)
    file_name = next((f for f in files if "orders" in f and f.endswith(".csv")), None)

    if not file_name:
        print("🚫 No orders file found.")
        return

    # Step 2: Check the ingest log for duplicates
    if os.path.exists(log_path):
        import pandas as pd
        log = pd.read_csv(log_path)
        if file_name in log["file_name"].values:
            print(f"⚠️ File '{file_name}' has already been ingested — skipping.")
            return
        else:
            print("✅ File not found in log — proceeding.")
    else:
        print("📝 No ingest log found — pipeline will create one.")

    print(f"\n📦 Starting pipeline for: {file_name}")

    # Step 3: Run each stage
    try:
        # TODO: Call each stage of the pipeline
        output_folder = ___.___(file_name, data_folder, archive_folder, insights_folder, log_path)
        ___.___(products_path, customers_path, output_folder)
        ___.___(products_path, customers_path, output_folder)

        print(f"✅ Pipeline completed for: {file_name}")
    except Exception as e:
        print(f"💥 Pipeline failed: {e}")


# ▶️ Run when this script is called
if __name__ == "__main__":
    run_pipeline()
