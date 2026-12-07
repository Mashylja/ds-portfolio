import json, re
import pandas as pd
from pathlib import Path


def parse_duration(s):
    """'1 ч. 5 мин. 30 сек.' -> секунды (ч*3600, мин*60)."""
    s = s.strip()
    h = re.search(r"(\d+)\s*ч", s)
    m = re.search(r"(\d+)\s*мин", s)
    sec = re.search(r"(\d+)\s*сек", s)
    return ((int(h.group(1)) * 3600 if h else 0)
            + (int(m.group(1)) * 60 if m else 0)
            + (int(sec.group(1)) if sec else 0)) or None


df = pd.read_csv("news_categorized.csv")
df["news_id"] = df["news_id"].astype(str)
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["year"] = df["date"].dt.year
csv_ids = set(df["news_id"])

# --- RUTUBE: точные секунды, 2024+ ---
videos = [json.loads(l) for l in Path("scratch/rutube_raw.jsonl").read_text(encoding="utf-8").splitlines()]
rutube = {}
for v in videos:
    for i in re.findall(r"\w+/(\d+)", " ".join(str(l) for l in v["kremlin_links"])):
        rutube.setdefault(i, []).append(v)

# --- сайт: пересчитываем ВСЕ длительности (старые были в «мин = сек») ---
site = [json.loads(l) for l in Path("scratch/multimedia_raw.jsonl").read_text(encoding="utf-8").splitlines()]
for r in site:
    r["duration_s"] = parse_duration(r["duration_raw"])

# --- разделение по мандатам: /events/president/ = действующий президент ---
putin = [r for r in site if r["date"] < "2008-05-07" or r["date"] >= "2012-05-07"]
medvedev = [r for r in site if "2008-05-07" <= r["date"] < "2012-05-07"]
print(f"Сайт: эпоха Путина {len(putin)} записей, эпоха Медведева {len(medvedev)} (в мерж не идут)")

site_by_id = {}
for r in putin:
    site_by_id.setdefault(r["news_id"], []).append(r)

all_ids = set(rutube) | set(site_by_id)
both = set(rutube) & set(site_by_id)
print(f"ID с видео: {len(all_ids)} (RUTUBE {len(rutube)}, сайт {len(site_by_id)}, оба {len(both)})")
print(f"Из них в CSV: {len(all_ids & csv_ids)}")
print("\nСекция × наличие в CSV (только эпоха Путина):")
for sec in ("news", "transcripts", "trips"):
    ids = {r["news_id"] for r in putin if r["section"] == sec}
    print(f"  {sec:<12} {len(ids):>5} всего, {len(ids & csv_ids):>5} в CSV ({len(ids & csv_ids) / max(len(ids), 1):.0%})")

# --- сводная таблица: RUTUBE приоритетнее (точные секунды) ---
recs = []
for nid in all_ids:
    if nid in rutube:
        v = min(rutube[nid], key=lambda x: x.get("published") or "")
        recs.append({"news_id": nid, "duration_s": v["duration"], "source": "rutube"})
    else:
        r = min(site_by_id[nid], key=lambda x: x["duration_s"] or 0)
        recs.append({"news_id": nid, "duration_s": r["duration_s"], "source": "site"})
vid_df = pd.DataFrame(recs)

df = df.merge(vid_df, on="news_id", how="left")
df["has_video"] = df["duration_s"].notna()
df["source"] = df["source"].fillna("")

print(f"\nЗаписей CSV с видео: {df['has_video'].sum()} из {len(df)} ({df['has_video'].mean():.1%})")
print(df[df.has_video]["source"].value_counts().to_string())

yr = df.groupby("year").agg(total=("news_id", "size"))
yr["with_video"] = df[df.has_video].groupby("year").size()
yr = yr.fillna(0)
yr["pct"] = yr.with_video / yr.total * 100
print("\nПокрытие по годам:")
for y, row in yr.iterrows():
    print(f"  {int(y)}: {int(row.with_video):>4} из {int(row.total):>5} ({row.pct:.0f}%)")

# --- суммарное экранное время по годам (эпоха сопоставимых ID) ---
hours = df[df.has_video & (df.year >= 2012)].groupby("year")["duration_s"].sum() / 3600
print("\nСуммарное экранное время по годам, часов:")
for y, h in hours.items():
    print(f"  {int(y)}: {h:,.0f}")

df.to_csv("news_videos.csv", index=False)
print("\nСохранено: news_videos.csv")