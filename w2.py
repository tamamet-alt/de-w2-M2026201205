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