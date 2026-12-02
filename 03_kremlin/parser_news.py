import requests
import re
import time
import csv
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36",
}

MONTHS = {
    "января": 1, "февраля": 2, "марта": 3, "апреля": 4,
    "мая": 5, "июня": 6, "июля": 7, "августа": 8,
    "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12,
}

DATE_RE = re.compile(
    r"(\d{1,2})(?:\s*[−-]\s*\d{1,2})?\s+"
    r"(января|февраля|марта|апреля|мая|июня|июля|августа|"
    r"сентября|октября|ноября|декабря)\s+(\d{4})\s+года")
TIME_RE = re.compile(r"(\d{1,2}:\d{2})")

def main():
    fields = ["news_id", "title", "date_raw", "day", "month", "year", "time"]
    seen_ids = set()
    total = 0

    with open("news.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()

        for page in range(1, 200):
            url = f"http://kremlin.ru/events/president/news/page/{page}"
            try:
                resp = requests.get(url, headers=headers, timeout=30)
            except requests.RequestException as e:
                print(f"page/{page}: ошибка — {e}, жду 10 секунд")
                time.sleep(10)
                continue

            if resp.status_code != 200:
                print(f"page/{page}: статус {resp.status_code} — конец среза")
                break

            soup = BeautifulSoup(resp.text, "html.parser")
            fresh = 0
            oldest_year = None

            for a in soup.select('a[href*="/events/president/news/"]'):
                title = a.get_text(" ", strip=True)
                news_id = a["href"].rstrip("/").split("/")[-1]
                if not news_id.isdigit() or news_id in seen_ids or not title:
                    continue
                seen_ids.add(news_id)

                card = a.find_parent(["article", "li", "div"])
                text = card.get_text(" | ", strip=True) if card else title

                m = DATE_RE.search(text)
                if not m:
                    continue  # паразиты вроде «Показать предыдущие...»
                day, month, year = int(m.group(1)), MONTHS[m.group(2)], int(m.group(3))
                t = TIME_RE.search(text)
                writer.writerow({
                    "news_id": news_id, "title": title, "date_raw": text,
                    "day": day, "month": month, "year": year,
                    "time": t.group(1) if t else "",
                })
                fresh += 1
                oldest_year = year

            f.flush()
            total += fresh
            print(f"page/{page}: +{fresh} записей, всего {total}, дошли до {oldest_year}")

            if oldest_year and oldest_year <= 2024:
                print("Дошли до 2024 года — срез собран")
                break

            time.sleep(1.5)

    print(f"\nГотово: {total} записей в news.csv")

if __name__ == "__main__":
    main()