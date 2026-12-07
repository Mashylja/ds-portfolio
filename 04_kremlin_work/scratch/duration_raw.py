import json, re

# 1) RUTUBE-видео длиннее 3,5 часов: что это и на какие новости ссылаются
print("=== RUTUBE-видео >= 3,5 ч ===")
sus_ids = set()
for line in open("scratch/rutube_raw.jsonl", encoding="utf-8"):
    v = json.loads(line)
    dur = v.get("duration") or 0
    if dur >= 12600:
        print(f"{dur // 3600} ч {(dur % 3600) // 60} мин | {str(v.get('title'))[:60]}")
        print(f"   published: {v.get('published')}")
        print(f"   kremlin_links: {v.get('kremlin_links')}")
        for l in v.get("kremlin_links", []):
            sus_ids |= set(re.findall(r"\w+/(\d+)", str(l)))

# 2) что за новости на сайте соответствуют этим ID
print("\n=== записи сайта по этим news_id ===")
for line in open("scratch/multimedia_raw.jsonl", encoding="utf-8"):
    r = json.loads(line)
    if r["news_id"] in sus_ids:
        print(r["news_id"], r["date"], repr(r.get("duration_raw")),
              r.get("section"), str(r.get("title"))[:60])