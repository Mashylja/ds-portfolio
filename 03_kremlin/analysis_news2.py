import pandas as pd

df = pd.read_csv("news.csv")
df = df[~df["title"].str.startswith("Показать")]

# --- Даты: приоритет ISO-метке из карточки, старый разбор как запасной ---
df["date_iso"] = pd.to_datetime(
    df["date_raw"].str.extract(r"(\d{4}-\d{2}-\d{2})", expand=False),
    errors="coerce")
df["date_old"] = pd.to_datetime(
    df[["year", "month", "day"]], errors="coerce")
df["date"] = df["date_iso"].fillna(df["date_old"])
df = df.dropna(subset=["date"])

mismatch = (df["date_iso"] != df["date_old"]).sum()
print(f"Записей, где дата заголовка расходится с датой карточки: {mismatch}")
print(f"Период: {df['date'].min():%d.%m.%Y} — {df['date'].max():%d.%m.%Y}")

# Чистим заголовок от служебного хвоста
df["title_clean"] = df["title"].str.split("Отдел редакции").str[0].str.strip()

# --- Дни тишины и самые длинные «паузы» ---
per_day = df.groupby("date").size()
full = pd.date_range(df["date"].min(), df["date"].max())
quiet = set(full.difference(per_day.index))
print(f"\nДней тишины: {len(quiet)} из {len(full)} ({len(quiet)/len(full):.0%})")

# Серии тихих дней подряд — кандидаты в отпуска
runs, start, prev = [], None, None
for d in full:
    if d in quiet:
        if start is None:
            start = d
    else:
        if start is not None:
            runs.append((start, prev))
        start = None
    prev = d
if start is not None:
    runs.append((start, prev))
runs.sort(key=lambda r: (r[1] - r[0]).days, reverse=True)
print("\nТоп-5 самых длинных пауз (дней подряд без публикаций):")
for a, b in runs[:5]:
    print(f"  {a:%d.%m.%Y} — {b:%d.%m.%Y}  ({(b-a).days + 1} дн.)")

# --- Выходные, праздники, вечер ---
df["wd"] = df["date"].dt.day_of_week
print(f"\nЗаписей в сб–вс: {(df['wd'] >= 5).sum()} ({(df['wd'] >= 5).mean():.0%})")
ny = df[(df["date"].dt.month == 1) & (df["date"].dt.day <= 8)]
print(f"Записей с 1 по 8 января: {len(ny)}")

df["hour"] = df["time"].str.split(":").str[0].astype(int)
print(f"Событий после 18:00: {(df['hour'] >= 18).sum()} ({(df['hour'] >= 18).mean():.0%})")

# --- Самый плотный день: что там было ---
peak = per_day.idxmax()
print(f"\nСамый плотный день: {peak:%d.%m.%Y} — {per_day.max()} записей")
print(df[df["date"] == peak]["title_clean"].to_string(index=False))

# --- Тихие дни по месяцам: где «отпуска»? ---
quiet_month = pd.Series([d.month for d in quiet]).value_counts().sort_index()
print("\nТихих дней по месяцам:")
print(quiet_month.to_string())

per_day.to_csv("news_per_day.csv", encoding="utf-8-sig")
print("\nСохранено: news_per_day.csv")