import requests
import re
import time
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36",
}

for page in [50, 100, 200, 300, 400]:
    url = f"http://kremlin.ru/events/president/trips/page/{page}"
    try:
        resp = requests.get(url, headers=headers, timeout=30)
    except requests.RequestException as e:
        print(f"page/{page}: ошибка запроса — {e}")
        continue

    ids = sorted(set(re.findall(r'/events/president/trips/(\d+)', resp.text)), reverse=True)
    if resp.status_code != 200 or not ids:
        print(f"page/{page}: статус {resp.status_code}, поездок {len(ids)} — конец архива?")
        continue

    # дата самой старой поездки на странице
    soup = BeautifulSoup(resp.text, "html.parser")
    link = soup.select_one('a[href*="/events/president/trips/"]')
    card = link.find_parent(["article", "li", "div"]) if link else None
    last_text = card.get_text(" | ", strip=True) if card else ""

    print(f"page/{page}: статус {resp.status_code}, поездок {len(ids)}, "
          f"ID от {ids[-1]} до {ids[0]}")
    print(f"   нижняя карточка: {last_text[:120]}")
    time.sleep(1.5)  # вежливая пауза