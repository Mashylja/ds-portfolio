import requests
import re
import time
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36",
}

# --- 1) Полный текст карточки: где живёт дата? ---
with open("trips_page.html", encoding="utf-8") as f:
    soup = BeautifulSoup(f.read(), "html.parser")

link = soup.select_one('a[href*="/events/president/trips/"]')
card = link.find_parent(["article", "li", "div"])
print("=== Текст первой карточки целиком ===")
print(card.get_text(" | ", strip=True))
print()

# --- 2) Проверка пагинации: отвечает ли сайт на ?page=2 ---
url2 = "http://kremlin.ru/events/president/trips?page=2"
resp = requests.get(url2, headers=headers, timeout=30)
print("Статус страницы 2:", resp.status_code)

if resp.status_code == 200:
    soup2 = BeautifulSoup(resp.text, "html.parser")
    ids = set(re.findall(r'/events/president/trips/(\d+)', resp.text))
    print("Ссылок на поездки на странице 2:", len(ids))
    for i in sorted(ids, reverse=True)[:5]:
        print(" ", i)
    with open("trips_page2.html", "w", encoding="utf-8") as f:
        f.write(resp.text)
    print("HTML сохранён в trips_page2.html")