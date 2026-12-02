import requests

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36",
}

url = "http://kremlin.ru/events/president/trips"

resp = requests.get(url, headers=headers, timeout=30)
print("Статус:", resp.status_code)
print("Длина ответа:", len(resp.text))

with open("trips_page.html", "w", encoding="utf-8") as f:
    f.write(resp.text)
print("HTML сохранён в trips_page.html")

import re
links = re.findall(r'/events/president/trips/\d+', resp.text)
print("Ссылок на поездки найдено:", len(set(links)))
for link in sorted(set(links))[:10]:
    print(" ", link)