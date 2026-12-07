import requests, re, time

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
           "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

RX = re.compile(
    r'href="(/events/president/(\w+)/(\d+)/videos)"[\s\S]{0,2000}?'
    r'<time class="media__published" datetime="(\d{4}-\d{2}-\d{2})"[\s\S]{0,300}?'
    r'Видео,\s*([^<\n]+)',
)

for d in ["01.06.2009", "01.12.2009", "01.06.2010", "01.12.2010", "01.06.2011", "01.12.2011"]:
    r = requests.get(f"http://kremlin.ru/multimedia/video/by-date/{d}", headers=headers, timeout=30)
    items = RX.findall(r.text)
    print(f"{d}: status={r.status_code}, видео={len(items)}")
    for href, sec, nid, date_iso, dur in items:
        print(f"   {sec}/{nid} {date_iso} {dur.strip()}")
    time.sleep(10)