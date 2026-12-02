import pandas as pd
import re

MONTHS = {
    "января": 1, "февраля": 2, "марта": 3, "апреля": 4,
    "мая": 5, "июня": 6, "июля": 7, "августа": 8,
    "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12,
}
DATE_RE = re.compile(
    r"(\d{1,2})\s+(января|февраля|марта|апреля|мая|июня|июля|августа|"
    r"сентября|октября|ноября|декабря)\s+(\d{4})\s+года(?:,\s*(\d{1,2}:\d{2}))?")

df = pd.read_csv("news.csv")
df = df[~df["title"].str.startswith("Показать")]

# --- Диагностика склейки ---
n_blocks = df["date_raw"].str.count("Отдел редакции")
print(f"Карточек с признаками склейки (>1 блока): {(n_blocks > 1).sum()}")

def extract(text):
    seg = text.split("Отдел редакции")[0]
    matches = list(DATE_RE.finditer(seg))
    if not matches:
        return pd.NaT, ""
    m = matches[-1]  # последняя дата перед «Отдел редакции» — своя
    d = pd.Timestamp(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
    return d, (m.group(4) or "")

res = df["date_raw"].map(extract)
df["date"] = res.map(lambda r: r[0])
df["time"] = res.map(lambda r: r[1])
df = df.dropna(subset=["date"])
print(f"С датой: {len(df)} записей")

# --- Контроль: для несклеенных карточек сверяем с ISO-штампом ---
iso = pd.to_datetime(
    df["date_raw"].str.extract(r"(\d{4}-\d{2}-\d{2})", expand=False),
    errors="coerce")
clean = n_reindexed = None  # placeholder
mask = (n_blocks == 1) & iso.notna()
agree = (df.loc[mask, "date"] == iso[mask]).mean()
print(f"Сверка с ISO на несклеенных карточках: {agree:.0%}")

# --- Метрики заново ---
per_day = df.groupby("date").size()
full = pd.date_range(df["date"].min(), df["date"].max())
quiet = set(full.difference(per_day.index))
print(f"\nДней тишины: {len(quiet)} из {len(full)} ({len(quiet)/len(full):.0%})")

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
print("\nТоп-5 пауз:")
for a, b in runs[:5]:
    print(f"  {a:%d.%m.%Y} — {b:%d.%m.%Y}  ({(b-a).days + 1} дн.)")

df["wd"] = df["date"].dt.day_of_week
print(f"\nЗаписей в сб–вс: {(df['wd'] >= 5).sum()} ({(df['wd'] >= 5).mean():.0%})")
df["hour"] = df["time"].str.split(":").str[0].astype("Int64")
ev = df[df["hour"].notna()]
print(f"Событий после 18:00: {(ev['hour'] >= 18).sum()} "
      f"({(ev['hour'] >= 18).mean():.0%})")

peak = per_day.idxmax()
print(f"\nСамый плотный день теперь: {peak:%d.%m.%Y} — {per_day.max()} записей")
print(df[df["date"] == peak]["title"].str.split("Отдел").str[0].to_string(index=False))

quiet_month = pd.Series([d.month for d in quiet]).value_counts().sort_index()
print("\nТихих дней по месяцам:")
print(quiet_month.to_string())

per_day.to_csv("news_per_day.csv", encoding="utf-8-sig")
print("\nСохранено: news_per_day.csv")