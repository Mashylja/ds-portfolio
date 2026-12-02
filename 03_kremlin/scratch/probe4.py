import requests
import re

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36",
}

def show(url, label):
    resp = requests.get(url, headers=headers, timeout=30)
    ids = set(re.findall(r'/events/president/trips/(\d+)', resp.text))
    print(f"{label}: статус {resp.status_code}, поездок {len(ids)}")
    print("  Примеры:", sorted(ids, reverse=True)[:5])
    return resp

# 1) Пагинация через путь
show("http://kremlin.ru/events/president/trips/page/2", "page/2")

# 2) Календарь: январь 2000 года
resp = show("http://kremlin.ru/events/president/trips/by-date/01.01.2000", "by-date 01.2000")
with open("trips_2000_01.html", "w", encoding="utf-8") as f:
    f.write(resp.text)
print("HTML сохранён в trips_2000_01.html")