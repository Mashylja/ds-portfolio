import pandas as pd
import re
import random
import requests

MONTHS = {"января": 1, "февраля": 2, "марта": 3, "апреля": 4,
          "мая": 5, "июня": 6, "июля": 7, "августа": 8,
          "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12}
DATE_RE = re.compile(
    r"(\d{1,2})\s+(января|февраля|марта|апреля|мая|июня|июля|августа|"
    r"сентября|октября|ноября|декабря)\s+(\d{4})\s+года(?:,\s*(\d{1,2}:\d{2}))?")
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36",
}

df = pd.read_csv("news.csv")
df = df[~df["title"].str.startswith("Показать")]

def extract(text):
    seg = text.split("Отдел редакции")[0]
    ms = list(DATE_RE.finditer(seg))
    if not ms:
        return pd.NaT, ""
    m = ms[-1]
    return pd.Timestamp(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1))), (m.group(4) or "")

res = df["date_raw"].map(extract)
df["date"] = res.map(lambda r: r[0])
df["time"] = res.map(lambda r: r[1])

# --- 1) Потерянные записи: что за формат? ---
lost = df[df["date"].isna()]
print(f"Записей без даты: {len(lost)}")
print(lost["title"].head(10).to_string(index=False))

# --- 2) Выборочная сверка с живой карточкой ---
sample = df.dropna(subset=["date"]).sample(5, random_state=7)
print("\nСверка с карточками на сайте:")
for _, row in sample.iterrows():
    r = requests.get(f"http://kremlin.ru/events/president/news/{row['news_id']}",
                     headers=headers, timeout=30)
    ms = list(DATE_RE.finditer(r.text.split("Отдел редакции")[0]))
    live = (f"{int(ms[-1].group(1)):02d}.{MONTHS[ms[-1].group(2)]:02d}."
            f"{ms[-1].group(3)}") if ms else "?"
    print(f"  {row['news_id']}: у нас {row['date']:%d.%m.%Y}, на карточке {live}")

# --- 3) Насколько велики расхождения с ISO ---
iso = pd.to_datetime(df["date_raw"].str.extract(r"(\d{4}-\d{2}-\d{2})", expand=False),
                     errors="coerce")
diff = (iso - df["date"]).dt.days.dropna()
print("\nРазница штампа обновления и даты события, дней:")
print(diff.describe().round(1))

# --- 4) Справедливая метрика выходных: доля занятых дней ---
per_day = df.groupby("date").size()
full = pd.date_range(df["date"].min(), df["date"].max())
cal = pd.DataFrame({"date": full})
cal["busy"] = cal["date"].isin(per_day.index)
cal["weekend"] = cal["date"].dt.day_of_week >= 5
print("\nДоля дней с публикациями:")
print(cal.groupby("weekend")["busy"].mean().round(2))