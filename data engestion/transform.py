import os
import pandas as pd

def run(products_path, customers_path, output_folder):

    # Load cleaned data
    cleaned_path = os.path.join(output_folder, "orders_clean.csv")
    orders = pd.read_csv(cleaned_path)
    products = pd.read_csv(products_path)
    customers = pd.read_csv(customers_path)

    # Rename 'name' fields to avoid conflicts
    products = products.rename(columns={"name": "product_name"})
    customers = customers.rename(columns={"name": "customer_name"})

    # Join product info
    orders = orders.merge(products[["product_id", "product_name", "price"]], on="product_id", how="left")

    # Calculate line_total
    orders["line_total"] = orders["quantity"] * orders["price"]

    # --- Business Metric 1: Top 3 Products by Revenue ---
    top_products = (
        orders.groupby("product_id")["line_total"]
        .sum()
        .reset_index()
        .rename(columns={"line_total": "total_revenue"})
        .merge(products[["product_id", "product_name"]], on="product_id", how="left")
        .sort_values("total_revenue", ascending=False)
        .head(3)
    )

    print("\n🏆 Top 3 Products by Revenue:")
    print(top_products[["product_name", "total_revenue"]])

    # --- Business Metric 2: Top 3 Customers by Spend ---
    top_customers = (
        orders.groupby("customer_id")["line_total"]
        .sum()
        .reset_index()
        .rename(columns={"line_total": "total_spend"})
        .merge(customers[["customer_id", "customer_name", "region"]], on="customer_id", how="left")
        .sort_values("total_spend", ascending=False)
        .head(3)
    )

    print("\n👑 Top 3 Customers by Spend:")
    print(top_customers[["customer_name", "region", "total_spend"]])

    return top_products, top_customers
