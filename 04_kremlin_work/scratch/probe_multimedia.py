import requests, re

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
           "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

r = requests.get("http://kremlin.ru/multimedia/video", headers=headers, timeout=30)
print(f"status={r.status_code}, bytes={len(r.text)}")

# сколько видеозаписей и с какими длительностями на первой странице
items = re.findall(r"(\d{1,2}\s+\w+\s+\d{4})\s+года[\s\S]{0,300}?Видео,\s*([^<\n]+)", r.text)
print(f"видео на странице: {len(items)}")
for d, dur in items[:10]:
    print(f"  {d}: {dur.strip()}")

# ищем ссылку «показать предыдущие» — формат пагинации
for href in sorted(set(re.findall(r'href="([^"]*video[^"]*)"', r.text))):
    print("href:", href)