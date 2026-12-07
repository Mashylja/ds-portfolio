import requests, re, time

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
           "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

r = requests.get("http://kremlin.ru/multimedia/video/page/675", headers=headers, timeout=30)
print(f"status={r.status_code}, bytes={len(r.text)}")

# все вхождения «Видео,» с окружением по 250 символов в обе стороны
for i, m in enumerate(re.finditer(r"Видео,\s*[^<\n]+", r.text)):
    start = max(0, m.start() - 250)
    chunk = r.text[start:m.end() + 100]
    chunk = re.sub(r"\s+", " ", chunk)          # схлопнуть переносы для читаемости
    print(f"\n--- вхождение {i + 1} ---")
    print(chunk)

time.sleep(1)