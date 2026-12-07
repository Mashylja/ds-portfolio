import time
import requests, re

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
           "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

for p in [692, 400, 200, 100]:
    r = requests.get(f"http://kremlin.ru/multimedia/video/page/{p}", headers=headers, timeout=30)
    items = re.findall(r"(\d{1,2}\s+\w+\s+\d{4})\s+года[\s\S]{0,300}?Видео,\s*([^<\n]+)", r.text)
    print(f"page/{p}: status={r.status_code}, видео={len(items)}")
    for d, dur in items[:3]:
        print(f"   {d}: {dur.strip()}")
    time.sleep(1.5)