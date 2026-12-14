import pandas as pd

ID = 2026201205
orders = pd.read_csv(f"orders_{ID}.csv")
customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)

log = []
def step(name, before, after, affected, reason):
    log.append({"addım": name, "əvvəl_sətir": before, "sonra_sətir": after,
                "təsir_edən_sətir": affected, "səbəb": reason})
    print(name, "| əvvəl:", before, "| sonra:", after, "| təsir:", affected)

def save_log():
    pd.DataFrame(log).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")

# ADDIM 1: orders tam dublikatlar
n = len(orders)
orders = orders.drop_duplicates()
step("orders: tam dublikat", n, len(orders), n - len(orders),
     "eyni sətir iki dəfə yüklənib (unikallıq)")

# ADDIM 2: boş məbləğ ("N/A")
n = len(orders)
orders = orders.dropna(subset=["amount"])
step("orders: boş məbləğ (N/A)", n, len(orders), n - len(orders),
     "məbləğ yoxdur, gəlir hesablamaq olmaz (tamlıq)")

# ADDIM 3: mənfi məbləğ
n = len(orders)
orders = orders[orders["amount"] > 0]
step("orders: mənfi məbləğ", n, len(orders), n - len(orders),
     "sifariş məbləği mənfi ola bilməz (düzgünlük)")

# ADDIM 4: gələcək tarix (2027)
orders["order_date"] = pd.to_datetime(orders["order_date"], format="%d.%m.%Y")
n = len(orders)
orders = orders[orders["order_date"] <= "2026-12-31"]
step("orders: gələcək tarix (2027)", n, len(orders), n - len(orders),
     "tarix 2026-dan kənardadır, mümkün deyil (vaxtında olma)")

# ADDIM 5: status standartlaşdırma
old_status = orders["status"].copy()
orders["status"] = orders["status"].str.strip().str.lower()
changed = (old_status != orders["status"]).sum()
step("orders: status standartlaşdırma", len(orders), len(orders), changed,
     "Completed/completed eyni status kimi birləşdirildi (ardıcıllıq)")

# ADDIM 6: customers dublikatlar
print("customers: təkrar customer_id:", customers["customer_id"].duplicated().sum())
print("customers: tam təkrar sətir:", customers.duplicated().sum())
n = len(customers)
customers = customers.drop_duplicates()
step("customers: tam dublikat", n, len(customers), n - len(customers),
     "eyni müştəri iki dəfə yüklənib, merge zamanı sətirləri çoxaldardı (unikallıq)")

# ADDIM 7: city standartlaşdırma
city_map = {"baku": "Bakı", "baki": "Bakı", "bakı": "Bakı",
            "gence": "Gəncə", "gəncə": "Gəncə", "ganja": "Gəncə",
            "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
            "lənkəran": "Lənkəran", "lankaran": "Lənkəran"}
old_city = customers["city"].copy()
customers["city"] = customers["city"].str.strip().str.lower().map(city_map)
print("customers: xəritədə olmayan şəhər:", customers["city"].isna().sum())
print(customers["city"].value_counts(dropna=False))
changed = (old_city != customers["city"]).sum()
step("customers: city standartlaşdırma", len(customers), len(customers), changed,
     "Bakı/BAKU/baki kimi variantlar 4 şəhərə birləşdirildi (ardıcıllıq)")

# ADDIM 7b: ekstremal məbləğ (outlier)
OUTLIER_LIMIT = 1000
n = len(orders)
orders = orders[orders["amount"] <= OUTLIER_LIMIT]
step("orders: ekstremal məbləğ (>1000)", n, len(orders), n - len(orders),
     "median 32.7 olduğu halda 2445-240985 aralığında, giriş/vahid səhvi ehtimalı (dəqiqlik)")

# ADDIM 8: orders + customers birləşdirmə
n = len(orders)
full = orders.merge(customers, on="customer_id", how="left",
                    validate="many_to_one", indicator=True)
print(full["_merge"].value_counts())
orphans = (full["_merge"] == "left_only").sum()
print("müştərisi tapılmayan sifariş:", orphans)
full["city"] = full["city"].fillna("Naməlum")
step("merge: müştərisi tapılmayan sifarişlər saxlandı", n, len(full), orphans,
     "müştəri cədvəlində yoxdur, city='Naməlum' yazıldı, sətir silinmədi (düzgünlük)")

# TAPŞIRIQ 4: analitik cədvəllər
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 20)

# (a) şəhər x ay gəlir (yalnız completed)
done = full[full["status"] == "completed"].copy()
done["month"] = done["order_date"].dt.to_period("M")
pivot = done.pivot_table(index="city", columns="month", values="amount",
                         aggfunc="sum", fill_value=0).round(2)
print("(a) şəhər x ay gəlir:")
print(pivot)

# (b) 1-ci və 2-ci sifariş arası günlərin medianı
d = full.sort_values(["customer_id", "order_date", "order_id"]).copy()
d["order_no"] = d.groupby("customer_id").cumcount() + 1
d["gap"] = d.groupby("customer_id")["order_date"].diff().dt.days
print("(b) 1-ci və 2-ci sifariş arası median gün:", d.loc[d["order_no"] == 2, "gap"].median())

# (c) ən çox gəlir
by_month = pivot.sum()
by_city = pivot.sum(axis=1)
best = pivot.stack()
print("(c) ən çox gəlirli ay:", by_month.idxmax(), by_month.max())
print("(c) ən çox gəlirli şəhər:", by_city.idxmax(), by_city.max())
print("(c) ən çox gəlirli şəhər+ay:", best.idxmax(), best.max())
print("ID:", ID)

save_log()