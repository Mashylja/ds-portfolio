import pandas as pd

df = pd.read_csv("news_clean.csv")
df["date"] = pd.to_datetime(df["date"])

# Концы паузы: что публиковалось до и сразу после тишины
w = df[(df["date"] >= "2008-07-25") & (df["date"] <= "2008-08-15")]
print("Записи вокруг паузы 31.07–06.08.2008:")
print(w[["date", "title"]].to_string(index=False))

# Первая запись после паузы — что её оборвало
first_after = df[df["date"] == "2008-08-07"]
print("\nПервая запись после паузы:")
print(first_after[["date", "title"]].to_string(index=False))

# А что было в поездках в эти недели
t = pd.read_csv("trips_clean.csv")
t["date"] = pd.to_datetime(dict(year=t["year"], month=t["month"], day=t["day"]), errors="coerce")
tw = t[(t["date"] >= "2008-07-20") & (t["date"] <= "2008-08-31")]
print("Поездки июля–августа 2008:")
print(tw[["date", "title", "region", "is_foreign"]].to_string(index=False))