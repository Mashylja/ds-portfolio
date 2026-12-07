import requests, time
import json, re
import pandas as pd
from pathlib import Path

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
           "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

# --- видео: news_id -> длительность ---
videos = [json.loads(l) for l in Path("scratch/rutube_raw.jsonl").read_text(encoding="utf-8").splitlines()]

rows = {}
for v in videos:
    ids = re.findall(r"\w+/(\d+)", " ".join(str(l) for l in v["kremlin_links"]))
    for i in ids:
        rows.setdefault(i, []).append(v)

print(f"Видео: {len(videos)}, уникальных news_id в ссылках: {len(rows)}")
multi = {k: len(vals) for k, vals in rows.items() if len(vals) > 1}
print(f"news_id с несколькими видео: {len(multi)}")   # одно событие — один ролик? проверим

df = pd.read_csv("news_categorized.csv")
df["news_id"] = df["news_id"].astype(str)

recs = []
for nid, vids in rows.items():
    v = min(vids, key=lambda x: x.get("published") or "")   # при дублях берём самое раннее
    recs.append({"news_id": nid, "duration_s": v["duration"],
                 "published": v.get("published"), "rutube_title": v["title"]})
vid_df = pd.DataFrame(recs)

df = df.merge(vid_df, on="news_id", how="left")
df["has_video"] = df["duration_s"].notna()
print(f"\nЗаписей CSV с видео: {df['has_video'].sum()} из {len(df)} ({df['has_video'].mean():.1%})")
print(f"\nПокрытие по категориям:")
cat = df[df.has_video].groupby("category").size().sort_values(ascending=False)
tot = df.groupby("category").size()
for c, n in cat.items():
    print(f"  {c:<25} {n:>5} из {tot[c]:>5} ({n / tot[c]:.0%})")

# --- статистика длительности ---
d = df.loc[df.has_video, "duration_s"] / 60
print(f"\nДлительность (мин): медиана={d.median():.1f}, среднее={d.mean():.1f}, "
      f"макс={d.max():.1f}, 25%={d.quantile(.25):.1f}, 75%={d.quantile(.75):.1f}")

stat = df[df.has_video].groupby("category")["duration_s"].agg(["count", "median", "mean"]).round(1) / 60
print(f"\nМедиана длительности по категориям (мин):")
print(stat["median"].sort_values(ascending=False))

m = df[df.has_video & df.title.str.contains("Послан|обращени", case=False, na=False)]
print(m[["title", "date", "duration_s"]].to_string(index=False))

top5 = df[df.has_video].nlargest(5, "duration_s")
print(top5[["title", "date", "duration_s"]].to_string(index=False))

df.to_csv("news_videos.csv", index=False)
print("\nСохранено: news_videos.csv")

# --- проверка: 26 ID из ссылок, которых нет в CSV ---
missing = set(rows) - set(df["news_id"])
print(f"\nID из ссылок, отсутствующие в CSV: {len(missing)}")

pub_by_id = {}
for v in videos:
    for i in re.findall(r"\w+/(\d+)", " ".join(str(l) for l in v["kremlin_links"])):
        pub_by_id.setdefault(i, v.get("published"))

for i in sorted(missing, key=int):          # key=int: иначе "81456" < "9" как строки
    print(f"  news/{i}: видео опубликовано {pub_by_id.get(i, '?')[:10]}")
    print(f"Самое раннее видео канала: {min(v['published'] for v in videos if v['published'])}")

# --- 26 ID: пропуск парсера или удалённое событие? ---
pub_by_id = {}
for v in videos:
    for i in re.findall(r"\w+/(\d+)", " ".join(str(l) for l in v["kremlin_links"])):
        pub_by_id.setdefault(i, v.get("published"))

df["date"] = pd.to_datetime(df["date"], errors="coerce")
for nid in sorted(set(pub_by_id) - set(df["news_id"]), key=int):
    d = (pub_by_id[nid] or "")[:10]
    n_day = int((df["date"] == pd.to_datetime(d)).sum())
    url = f"http://kremlin.ru/events/president/news/{nid}"
    try:
        r = requests.get(url, headers=headers, timeout=20)
        status = r.status_code
    except requests.RequestException as e:
        status = type(e).__name__
    print(f"news/{nid}: видео от {d}, в CSV за этот день {n_day} записей, статус {status}")
    time.sleep(1.5)