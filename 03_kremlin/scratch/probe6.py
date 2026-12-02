import requests
import re
import time

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36",
}

for page in [1, 100]:
    url = f"http://kremlin.ru/events/president/news/page/{page}"
    resp = requests.get(url, headers=headers, timeout=30)
    ids = set(re.findall(r'/events/president/news/(\d+)', resp.text))
    print(f"news page/{page}: статус {resp.status_code}, записей {len(ids)}")

    # образец карточки — смотрим формат даты со временем
    first = re.search(r'href="/events/president/news/(\d+)"', resp.text)
    if first:
        card = requests.get(
            f"http://kremlin.ru/events/president/news/{first.group(1)}",
            headers=headers, timeout=30)
        m = re.search(r'\d{1,2}\s+\S+\s+\d{4}\s+года[^<]*', card.text)
        print("  Дата в карточке:", m.group(0) if m else "не найдена")
    time.sleep(1.5)