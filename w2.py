import pandas as pd

ID = 2026201205
print("ID:", ID)

orders = pd.read_csv(f"orders_{ID}.csv")
customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)

for name, df in [("orders", orders), ("customers", customers)]:
    print("=====", name, "=====")
    print("shape:", df.shape)
    df.info()
    print(df.isna().sum())

print(orders["status"].value_counts(dropna=False))
print(customers["city"].value_counts(dropna=False))
print(orders["amount"].describe())
print(orders.sample(15, random_state=1))
print("--- əlavə yoxlamalar ---")
print("orders: tam dublikat sətir:", orders.duplicated().sum())
print("orders: təkrar order_id:", orders["order_id"].duplicated().sum())
print("customers: təkrar customer_id:", customers["customer_id"].duplicated().sum())
print("orders: amount < 0:", (orders["amount"] < 0).sum())
print("orders: 2027 tarixli:", (orders["order_date"].str[-4:] == "2027").sum())
print("orders: müştərisi customers-də olmayan:", (~orders["customer_id"].isin(customers["customer_id"])).sum())