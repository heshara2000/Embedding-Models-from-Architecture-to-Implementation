orders = pd.read_csv(cleaned_path)


products_renamed = products.rename(columns={"name": "product_name"})
customers_renamed = customers.rename(columns={"name": "customer_name"})

## merge product info into orders

orders = orders.merge(
    products_renamed[["product_id", "product_name", "price"]],
    on="product_id",
    how="left"
)


## caqlculate the line total
orders["line_total"] = orders["quantity"] * orders["price"]

# preview enriched orders

orders_preview = orders[[
    "order_id",
    "customer_name",
    "product_name",
    "quantity",
    "price",
    "line_total"
]].head(10)

print("🧾 Order Calculations (first 10 rows):")
print(orders_preview)



## Top 3 products by revenue

top_products = (
    orders.groupby("product_id")["line_total"]
    .sum()
    .reset_index()
    .rename(columns={"line_total": "total_revenue"})
    .merge(products_renamed, on="product_id", how="left")
    .sort_values("total_revenue", ascending=False)
    .head(3)
)


print("🏆 Top 3 Products by Revenue:")
print(top_products[["product_name", "total_revenue"]])

top_customers = (
    orders.groupby("customer_id")["line_total"]
    .sum()
    .reset_index()
    .rename(columns={"line_total": "total_spend"})
    .merge(customers_renamed[["customer_id", "customer_name"]], on="customer_id", how="left")
    .sort_values("total_spend", ascending=False)
    .head(3)
)


print("👑 Top 3 Customers by Spend:")
print(top_customers[["customer_name", "total_spend"]])

