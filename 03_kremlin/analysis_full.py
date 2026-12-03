import pandas as pd
import re
import matplotlib.pyplot as plt

plt.rcParams["figure.figsize"] = (13, 5)
plt.rcParams["font.size"] = 11
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "#fafbfc"
plt.rcParams["axes.edgecolor"] = "#c8ced6"
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.color"] = "#e2e7ec"
plt.rcParams["grid.linewidth"] = 0.8
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False
plt.rcParams["axes.prop_cycle"] = plt.cycler(
    color=["#1f4e79", "#e07a3f", "#4c9f70", "#a05eb5"])
plt.rcParams["lines.linewidth"] = 2.5

MONTHS = {"января": 1, "февраля": 2, "марта": 3, "апреля": 4,
          "мая": 5, "июня": 6, "июля": 7, "августа": 8,
          "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12}
DATE_RE = re.compile(
    r"(\d{1,2})\s+(января|февраля|марта|апреля|мая|июня|июля|августа|"
    r"сентября|октября|ноября|декабря)\s+(\d{4})\s+года(?:,\s*(\d{1,2}:\d{2}))?")

df = pd.read_csv("news_full.csv", dtype={"news_id": str})
# 31.12.1999: оставляем только записи, где Путин — действующее лицо
is1999 = df["year"] == 1999
putin_1999 = df["title"].str.contains("Путин", na=False)
df = df[~is1999 | putin_1999]
# проект — только о В.В. Путине в статусе Президента РФ.
# Исключаем срок Д.А. Медведева: 08.05.2008-07.05.2012
df = df[~((df["year"] >= 2009) & (df["year"] <= 2011))]
late = (df["year"] == 2008) & ((df["month"] > 5) | ((df["month"] == 5) & (df["day"] > 7)))
df = df[~late]
early = (df["year"] == 2012) & ((df["month"] < 5) | ((df["month"] == 5) & (df["day"] < 8)))
df = df[~early]
df = df.drop_duplicates(subset="news_id")
df = df[~df["title"].astype(str).str.startswith("Показать")]

def extract(text):
    seg = str(text).split("Отдел редакции")[0]
    ms = list(DATE_RE.finditer(seg))
    if not ms:
        return pd.NaT, ""
    m = ms[-1]
    return pd.Timestamp(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1))), (m.group(4) or "")

res = df["date_raw"].map(extract)
df["date"] = res.map(lambda r: r[0])
df["time"] = res.map(lambda r: r[1])
df = df.dropna(subset=["date"])
df = df[~df["date"].between("2008-05-08", "2012-05-06")]  # только сроки Путина
print(f"Записей с датой: {len(df)}")
print(f"Период: {df['date'].min():%d.%m.%Y} — {df['date'].max():%d.%m.%Y}")

df["year"] = df["date"].dt.year
df["hour"] = df["time"].str.split(":").str[0].astype("Int64")
df["wd"] = df["date"].dt.day_of_week

# --- 1) Доля дней с публикациями по годам ---
full = pd.date_range(df["date"].min(), df["date"].max())
cal = pd.DataFrame({"date": full})
cal["busy"] = cal["date"].isin(df.groupby("date").size().index)
cal["year"] = cal["date"].dt.year
cal["weekend"] = cal["date"].dt.day_of_week >= 5
cal = cal[~cal["date"].between("2008-05-08", "2012-05-06")]  # только сроки Путина
cal = cal[cal["date"].dt.year >= 2000]  # убрать корзину «1995» из одного дня
busy_year = cal.groupby("year")["busy"].mean() * 100

full_years = range(2000, 2027)
ser = busy_year.reindex(full_years)  # busy_year — ваша переменная с годовым рядом; NaN на 2009–2011 разорвёт линию

fig, ax = plt.subplots()
ax.axvspan(2008.35, 2012.35, color="#f3eef9", zorder=0)
colors = ["#7fa8c9" if y in (2008, 2012) else "#1f4e79" for y in ser.index]
ax.bar(ser.index, ser.values, color=colors, width=0.75)
ax.set_title("Доля дней года с публикациями, 2000–2026", loc="left", pad=14)
ax.set_ylabel("% дней с записями")
ax.set_ylim(75, 100)
ax.set_xticks(range(2000, 2027, 5))
ax.text(2010.45, 77, "2008–2012:\nкаденция\nМедведева", ha="center",
        fontsize=9, color="#a05eb5")

fig.tight_layout()
fig.savefig("busy_share_by_year.png", dpi=150)
plt.close(fig)
print("\nСохранено: busy_share_by_year.png")
print(busy_year.round(0).to_string())

# --- 2) Топ-10 пауз (только сроки Путина, без склейки через 2008-2012) ---
SEGMENTS = [("1999-12-31", "2008-05-06"), ("2012-05-07", "2026-12-01")]
runs = []
for seg_start, seg_end in SEGMENTS:
    seg_days = pd.date_range(seg_start, seg_end)
    seg_busy = df[(df["date"] >= seg_start) & (df["date"] <= seg_end)].groupby("date").size()
    quiet_seg = set(seg_days.difference(seg_busy.index))
    s = None
    for d in seg_days:
        if d in quiet_seg:
            if s is None:
                s = d
        else:
            if s is not None:
                runs.append((s, d - pd.Timedelta(days=1)))
                s = None
    if s is not None:
        runs.append((s, seg_days[-1]))
runs.sort(key=lambda r: (r[1] - r[0]).days, reverse=True)
print("\nТоп-10 самых длинных пауз (только сроки Путина):")
for a, b in runs[:10]:
    print(f"  {a:%d.%m.%Y} — {b:%d.%m.%Y}  ({(b - a).days + 1} дн.)")

# --- 3) Будни против выходных по десятилетиям ---
cal["decade"] = (cal["year"] // 5) * 5
print("\nДоля дней с публикациями, будни/выходные:")
print(cal.pivot_table(index="decade", columns="weekend",
                      values="busy", aggfunc="mean").round(2))

# --- 4) Вечерние события по годам ---
ev = df[df["hour"].notna()]
evening_year = (ev.assign(e=ev["hour"] >= 18)
                  .groupby("year")["e"].mean() * 100).round(0)
print("\nДоля событий после 18:00 по годам, %:")
print(evening_year.to_string())

# --- 5) Интенсивность: записей в день по годам ---
rate = df.groupby("year").size() / cal.groupby("year").size()
print("\nЗаписей в календарный день по годам:")
print(rate.round(1).to_string())

df.to_csv("news_clean.csv", index=False, encoding="utf-8-sig")
busy_year.round(0).to_csv("busy_share_by_year.csv", encoding="utf-8-sig")
print("\nСохранено: news_clean.csv, busy_share_by_year.csv")