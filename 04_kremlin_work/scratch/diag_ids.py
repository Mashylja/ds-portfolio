import json
import pandas as pd
from pathlib import Path

site = [json.loads(l) for l in Path("scratch/multimedia_raw.jsonl").read_text(encoding="utf-8").splitlines()]
old_news = sorted(int(r["news_id"]) for r in site if r["section"] == "news" and r["date"] < "2012-01-01")
print(f"сайт, news до 2012: {len(old_news)} записей, ID от {old_news[0]} до {old_news[-1]}")

df = pd.read_csv("news_videos.csv")
old_csv = df[df["year"] < 2012]["news_id"].astype(int)
print(f"CSV до 2012: {len(old_csv)} записей, ID от {old_csv.min()} до {old_csv.max()}")
print(f"пересечение ID: {old_csv.isin(old_news).sum()}")