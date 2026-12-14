import time, statistics
import pandas as pd
import polars as pl

ID = 2026201205
OUTLIER_LIMIT = 1000
CITY_MAP = {"baku": "Bakı", "baki": "Bakı", "bakı": "Bakı",
            "gence": "Gəncə", "gəncə": "Gəncə", "ganja": "Gəncə",
            "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
            "lənkəran": "Lənkəran", "lankaran": "Lənkəran"}


def run_pandas():
    o = pd.read_csv(f"orders_{ID}.csv").drop_duplicates()
    o = o.dropna(subset=["amount"])
    o = o[o["amount"] > 0]
    o["order_date"] = pd.to_datetime(o["order_date"], format="%d.%m.%Y")
    o = o[o["order_date"] <= "2026-12-31"]
    o["status"] = o["status"].str.strip().str.lower()
    o = o[o["amount"] <= OUTLIER_LIMIT]
    c = pd.read_json(f"customers_{ID}.jsonl", lines=True).drop_duplicates()
    c["city"] = c["city"].str.strip().str.lower().map(CITY_MAP)
    full = o.merge(c[["customer_id", "city"]], on="customer_id", how="left",
                   validate="many_to_one")
    full["city"] = full["city"].fillna("Naməlum")
    done = full[full["status"] == "completed"].copy()
    done["month"] = done["order_date"].dt.strftime("%Y-%m")
    return done.pivot_table(index="city", columns="month", values="amount",
                            aggfunc="sum", fill_value=0).round(2)


def polars_plan():
    orders = (
        pl.scan_csv(f"orders_{ID}.csv", schema_overrides={"amount": pl.Utf8})
        .unique(maintain_order=True)
        .with_columns(
            pl.col("amount").cast(pl.Float64, strict=False),
            pl.col("order_date").str.to_date("%d.%m.%Y"),
            pl.col("status").str.strip_chars().str.to_lowercase(),
        )
        .filter(pl.col("amount").is_not_null())
        .filter(pl.col("amount") > 0)
        .filter(pl.col("order_date") <= pl.date(2026, 12, 31))
        .filter(pl.col("amount") <= OUTLIER_LIMIT)
    )
    customers = (
        pl.scan_ndjson(f"customers_{ID}.jsonl")
        .unique(maintain_order=True)
        .select(
            "customer_id",
            pl.col("city").str.strip_chars().str.to_lowercase()
              .replace_strict(CITY_MAP, default=None, return_dtype=pl.Utf8),
        )
    )
    return (
        orders.join(customers, on="customer_id", how="left", validate="m:1")
        .with_columns(pl.col("city").fill_null("Naməlum"))
        .filter(pl.col("status") == "completed")
        .with_columns(pl.col("order_date").dt.strftime("%Y-%m").alias("month"))
        .group_by("city", "month")
        .agg(pl.col("amount").sum().alias("amount"))
    )


def run_polars():
    wide = polars_plan().collect().pivot(
        on="month", index="city", values="amount", aggregate_function="sum")
    cols = sorted(c for c in wide.columns if c != "city")
    return (wide.select("city", *cols)
                .fill_null(0)
                .with_columns(pl.col(cols).round(2))
                .sort("city"))


def measure(f, n=3):
    times = []
    for _ in range(n):
        t = time.perf_counter()
        f()
        times.append(time.perf_counter() - t)
    return statistics.median(times), times


if __name__ == "__main__":
    print("ID:", ID)
    a = run_pandas().sort_index()
    b = run_polars().to_pandas().set_index("city").sort_index()
    b = b[a.columns]
    print("pandas pivot shape:", a.shape, "| polars pivot shape:", b.shape)
    print("max fərq:", round((a - b.astype(float)).abs().max().max(), 4))
    print("nəticələr eynidir:", bool(((a - b.astype(float)).abs() < 0.05).all().all()))

    mp, tp = measure(run_pandas)
    ml, tl = measure(run_polars)
    print("pandas 3 ölçmə:", [round(x, 3) for x in tp], "| orta (median):", round(mp, 3), "san")
    print("polars 3 ölçmə:", [round(x, 3) for x in tl], "| orta (median):", round(ml, 3), "san")
    print("Polars", round(mp / ml, 1), "dəfə sürətlidir")

    plan = polars_plan().explain(optimized=True)
    print(plan)
    with open("polars_explain.txt", "w", encoding="utf-8") as f:
        f.write(plan)
    print("ID:", ID)