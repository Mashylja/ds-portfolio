import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["figure.figsize"] = (12, 5)
plt.rcParams["font.size"] = 11

df = pd.read_csv("news.csv")
df = df.dropna(subset=["year"])
df["date"] = pd.to_datetime(
    df[["year", "month", "day"]].astype(int).rename(
        columns={"year": "year", "month": "month", "day": "day"}))

print(f"Записей: {len(df)}")
print(f"Период: {df['date'].min().date()} — {df['date'].max().date()}")
print(f"Записей со временем: {(df['time'].notna()).sum()}")

# --- 1) Дни тишины: сколько дней без единой публичной записи ---
full_days = (df["date"].max() - df["date"].min()).days + 1
busy = df["date"].nunique()
quiet_days = full_days - busy
print(f"\nКалендарных дней: {full_days}")
print(f"Дней с публикациями: {busy}")
print(f"Дней тишины: {quiet_days} ({quiet_days/full_days:.0%})")

# --- 2) Записей в день: распределение ---
per_day = df.groupby("date").size()
print("\nЗаписей в день — статистика:")
print(per_day.describe().round(2))
print(f"\nСамый плотный день: {per_day.idxmax().date()} — {per_day.max()} записей")

# --- 3) Выходные и праздники ---
df["weekday"] = df["date"].dt.dayofweek  # 0 = понедельник, 6 = воскресенье
weekend = df[df["weekday"] >= 5]
print(f"\nПубликаций в субботу и воскресенье: {len(weekend)} "
      f"({len(weekend)/len(df):.0%} всех записей)")

# 1 января и близкие праздники
newyear = df[(df["date"].dt.month == 1) & (df["date"].dt.day <= 7)]
print(f"Записей с 1 по 7 января: {len(newyear)}")
print(newyear[["date", "title"]].head(10).to_string(index=False))

# --- 4) Вечерние события (если время распозналось) ---
ev = df.dropna(subset=["time"])
if len(ev):
    ev["hour"] = ev["time"].str.split(":").str[0].astype(int)
    evening = ev[ev["hour"] >= 18]
    print(f"\nСобытий после 18:00: {len(evening)} ({len(evening)/len(ev):.0%})")
    print(evening[["date", "time", "title"]].tail(10).to_string(index=False))
else:
    print("\nВремя не распозналось — блок вечерних событий пропускаем")

# --- 5) Календарная карта: публикации по дням ---
daily = df.groupby("date").size()
fig, ax = plt.subplots()
ax.bar(daily.index, daily.values, width=1.0, color="#4C72B0")
ax.set_title("Публичные события Президента по дням, 2024–2026", loc="left")
ax.set_ylabel("Записей в день")
plt.tight_layout()
plt.savefig("news_by_day.png", dpi=150)
print("\nСохранено: news_by_day.png")