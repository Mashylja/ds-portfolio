import pandas as pd

df = pd.read_csv("news_clean.csv")
df["date"] = pd.to_datetime(df["date"])

# Только В.В. Путин. Границы аккуратно: 07.05.2008 — последний рабочий день
# Путина во 2-м сроке (оставляем), 07.05.2012 — первый день 3-го срока (оставляем).
# Исключаем 08.05.2008 — 06.05.2012.
df = df[~df["date"].between("2008-05-08", "2012-05-06")].copy()

TERMS = [
    ("1-й срок", "1999-12-31", "2004-05-06"),
    ("2-й срок", "2004-05-07", "2008-05-06"),
    ("3-й срок", "2012-05-07", "2018-05-06"),
    ("4-й срок", "2018-05-07", "2024-05-06"),
    ("5-й срок", "2024-05-07", "2026-12-01"),
]

# Доля дней с публикациями по срокам, будни/выходные
rows = []
for name, start, end in TERMS:
    t = df[(df["date"] >= start) & (df["date"] <= end)]
    busy = set(t["date"].dt.normalize())
    days = pd.date_range(start, end)
    wd = [d for d in days if d.weekday() < 5]
    we = [d for d in days if d.weekday() >= 5]
    rows.append({
        "term": name,
        "period": f"{start[:10]} .. {end[:10]}",
        "busy_weekday_pct": round(100 * sum(d in busy for d in wd) / len(wd), 1) if wd else None,
        "busy_weekend_pct": round(100 * sum(d in busy for d in we) / len(we), 1) if we else None,
        "news_per_day": round(len(t) / len(days), 2),
    })
terms = pd.DataFrame(rows)
print("Доля дней с публикациями по срокам В.В. Путина:")
print(terms.to_string(index=False))
terms.to_csv("busy_share_by_term.csv", index=False)

# Топ-10 пауз внутри каждого срока (без склейки через исключённый период)
def top_pauses(seg, label):
    d = pd.Series(sorted(pd.unique(seg)))
    prev = d.shift(1)
    gap = (d - prev).dt.days - 1
    res = pd.DataFrame({"prev": prev, "next": d, "gap": gap, "term": label}).dropna()
    return res[res["gap"] > 0]

parts = []
for name, start, end in TERMS:
    seg = df[(df["date"] >= start) & (df["date"] <= end)]["date"]
    parts.append(top_pauses(seg, name))
p = pd.concat(parts).sort_values("gap", ascending=False).head(10)

print("\nТоп-10 пауз (только Путин):")
for _, r in p.iterrows():
    print(f"  {r['prev']:%d.%m.%Y} — {r['next']:%d.%m.%Y}  ({int(r['gap'])} дн.)  {r['term']}")
p.to_csv("top_pauses_putin.csv", index=False)
