orders_path = output_path
products_path = "data/products.csv"
customers_path = "data/customers.csv"

orders = pd.read_csv(orders_path)
products = pd.read_csv(products_path)
customers = pd.read_csv(customers_path)


orders_raw = orders.copy()

missing_mask = orders[expected_cols].isnull().any(axis=1)
dropped_ids = orders.loc[missing_mask, "order_id"].tolist()
orders = orders[~missing_mask]

print(f"❌ Removed {len(dropped_ids)} rows with missing values in required fields: {dropped_ids}")


orders["order_date_parsed"] = pd.to_datetime(orders["order_date"], errors="coerce")
invalid_dates = orders["order_date_parsed"].isnull()
dropped_ids = orders.loc[invalid_dates, "order_id"].tolist()
orders = orders[~invalid_dates]

print(f"❌ Removed {len(dropped_ids)} rows with invalid order_date: {dropped_ids}")

# drop rows with invalid numeric values
numeric_fields = ['customer_id', 'product_id', 'quantity']
invalid_numeric_mask = pd.Series(False, index=orders.index)



## loop through each numeric field

for field in numeric_fields:
    # Try to coerce to numeric
    orders[f"{field}_checked"] = pd.to_numeric(orders[field], errors="coerce")

    # Check for invalid or negative values
    invalids = orders[f"{field}_checked"].isnull() | (orders[f"{field}_checked"] < 0)

    if invalids.any():
        dropped = orders.loc[invalids, "order_id"].tolist()
        print(f"❌ Removed {len(dropped)} rows with invalid {field}: {dropped}")
        invalid_numeric_mask |= invalids


orders = orders[~invalid_numeric_mask]

# Convert valid numeric fields to integers and clean helper columns

orders["customer_id"] = orders["customer_id_checked"].astype(int)
orders["product_id"] = orders["product_id_checked"].astype(int)
orders["quantity"] = orders["quantity_checked"].astype(int)


orders.drop(columns=[f"{field}_checked" for field in numeric_fields], inplace=True)


duplicates = orders.duplicated()
dropped_ids = orders.loc[duplicates, "order_id"].tolist()
orders = orders[~duplicates]

print(f"❌ Removed {len(dropped_ids)} duplicate rows: {dropped_ids}")


## remove rows with invalid customer id


valid_customer_ids = set(customers["customer_id"])
invalid_customers = ~orders["customer_id"].isin(valid_customer_ids)
dropped_ids = orders.loc[invalid_customers, "order_id"].tolist()
orders = orders[~invalid_customers]

print(f"❌ Removed {len(dropped_ids)} rows with invalid customer_id: {dropped_ids}")



valid_product_ids = set(products["product_id"])
invalid_products = ~orders["product_id"].isin(valid_product_ids)
dropped_ids = orders.loc[invalid_products, "order_id"].tolist()
orders = orders[~invalid_products]

print(f"❌ Removed {len(dropped_ids)} rows with invalid product_id: {dropped_ids}")


## log all droped rows

dropped_rows = orders_raw.loc[~orders_raw["order_id"].isin(orders["order_id"])].copy()

if not dropped_rows.empty:
    dropped_path = os.path.join(output_folder, "orders_dropped.csv")
    dropped_rows.to_csv(dropped_path, index=False)
    print(f"📝 Saved {len(dropped_rows)} dropped rows to: {dropped_path}")
else:
    print("✅ No rows were dropped during cleaning.")


## save cleaned data

orders = orders.drop(columns=["order_date_parsed"]).reset_index(drop=True)

cleaned_path = os.path.join(output_folder, "orders_clean.csv")
orders.to_csv(cleaned_path, index=False)

print(f"✅ Cleaned data saved to: {cleaned_path}")

