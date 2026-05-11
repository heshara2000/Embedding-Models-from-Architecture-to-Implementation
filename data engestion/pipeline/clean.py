import os
import pandas as pd

def run(products_path, customers_path, output_folder):

    # Load ingested data
    orders_path = os.path.join(output_folder, "orders_ingested.csv")
    orders = pd.read_csv(orders_path)
    orders_raw = orders.copy()

    # Load lookup tables
    products = pd.read_csv(products_path)
    customers = pd.read_csv(customers_path)

    # ROW-LEVEL CHECKS
    print("\n🧼 Cleaning started...")

    # 1. Missing values in required fields
    required_fields = ['order_id', 'customer_id', 'product_id', 'quantity', 'order_date']
    missing_mask = orders[required_fields].isnull().any(axis=1)
    dropped_ids = orders.loc[missing_mask, "order_id"].tolist()
    print(f"❌ Removed {len(dropped_ids)} rows with missing values: {dropped_ids}")
    orders = orders[~missing_mask]

    # 2. Invalid order_date format
    orders["order_date_parsed"] = pd.to_datetime(orders["order_date"], errors="coerce")
    invalid_dates = orders["order_date_parsed"].isnull()
    dropped_ids = orders.loc[invalid_dates, "order_id"].tolist()
    print(f"❌ Removed {len(dropped_ids)} rows with invalid order_date: {dropped_ids}")
    orders = orders[~invalid_dates]

    # 3. Invalid or negative numeric fields
    numeric_fields = ['customer_id', 'product_id', 'quantity']
    invalid_mask = pd.Series(False, index=orders.index)

    for field in numeric_fields:
        orders[f"{field}_checked"] = pd.to_numeric(orders[field], errors="coerce")
        bad_values = orders[f"{field}_checked"].isnull() | (orders[f"{field}_checked"] < 0)
        dropped = orders.loc[bad_values, "order_id"].tolist()
        print(f"❌ Removed {len(dropped)} rows with invalid {field}: {dropped}")
        invalid_mask |= bad_values

    orders = orders[~invalid_mask]

    # 4. Convert numeric fields to int
    for field in numeric_fields:
        orders[field] = orders[f"{field}_checked"].astype(int)
        orders.drop(columns=[f"{field}_checked"], inplace=True)

    # 5. Remove duplicates
    duplicates = orders.duplicated()
    dropped_ids = orders.loc[duplicates, "order_id"].tolist()
    print(f"❌ Removed {len(dropped_ids)} duplicate rows: {dropped_ids}")
    orders = orders[~duplicates]

    # TABLE-LEVEL CHECKS

    # 6. Invalid customer_id
    valid_customer_ids = set(customers["customer_id"])
    invalid_customers = ~orders["customer_id"].isin(valid_customer_ids)
    dropped_ids = orders.loc[invalid_customers, "order_id"].tolist()
    print(f"❌ Removed {len(dropped_ids)} rows with invalid customer_id: {dropped_ids}")
    orders = orders[~invalid_customers]

    # 7. Invalid product_id
    valid_product_ids = set(products["product_id"])
    invalid_products = ~orders["product_id"].isin(valid_product_ids)
    dropped_ids = orders.loc[invalid_products, "order_id"].tolist()
    print(f"❌ Removed {len(dropped_ids)} rows with invalid product_id: {dropped_ids}")
    orders = orders[~invalid_products]

    # Save dropped rows (comparison with raw)
    dropped_rows = orders_raw.loc[~orders_raw["order_id"].isin(orders["order_id"])]
    dropped_path = os.path.join(output_folder, "orders_dropped.csv")

    if not dropped_rows.empty:
        dropped_rows.to_csv(dropped_path, index=False)
        print(f"📝 Saved {len(dropped_rows)} dropped rows to: {dropped_path}")
    else:
        print("✅ No rows were dropped during cleaning.")

    # Final cleanup
    orders = orders.drop(columns=["order_date_parsed"]).reset_index(drop=True)
    cleaned_path = os.path.join(output_folder, "orders_clean.csv")
    orders.to_csv(cleaned_path, index=False)
    print(f"✅ Cleaned data saved to: {cleaned_path}")
