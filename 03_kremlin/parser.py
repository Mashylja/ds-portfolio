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
    r"сентября|октября|ноября|декабря)\s+(\d{4})\s+года"
)

def parse_date(text):
    """Возвращает (день, месяц, год) из фрагмента '27 ноября 2026 года'.
    Для диапазона '17 − 19 ноября' берёт первый день."""
    m = DATE_RE.search(text)
    if not m:
        return None, None, None
    return int(m.group(1)), MONTHS[m.group(2)], int(m.group(3))

def parse_page(html):
    """Достаёт из страницы список карточек поездок."""
    soup = BeautifulSoup(html, "html.parser")
    rows, seen = [], set()
    for a in soup.select('a[href*="/events/president/trips/"]'):
        title = a.get_text(" ", strip=True)
        if not title:
            continue
        trip_id = a["href"].rstrip("/").split("/")[-1]
        if trip_id in seen or not trip_id.isdigit():
            continue
        seen.add(trip_id)
        card = a.find_parent(["article", "li", "div"])
        text = card.get_text(" | ", strip=True) if card else title
        day, month, year = parse_date(text)
        rows.append({
            "trip_id": trip_id,
            "title": title,
            "date_raw": text,
            "day": day,
            "month": month,
            "year": year,
        })
    return rows

def main():
    fields = ["trip_id", "title", "date_raw", "day", "month", "year"]
    seen_ids = set()
    total = 0

    with open("trips.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()

        for page in range(1, 200):  # с запасом; обрыв поймаем сами
            url = f"http://kremlin.ru/events/president/trips/page/{page}"
            try:
                resp = requests.get(url, headers=headers, timeout=30)
            except requests.RequestException as e:
                print(f"page/{page}: ошибка — {e}, жду 10 секунд и продолжаю")
                time.sleep(10)
                continue

            if resp.status_code != 200:
                print(f"page/{page}: статус {resp.status_code} — конец архива")
                break

            rows = parse_page(resp.text)
            fresh = [r for r in rows if r["trip_id"] not in seen_ids]
            if not fresh:
                print(f"page/{page}: нет новых поездок — конец архива")
                break

            for r in fresh:
                seen_ids.add(r["trip_id"])
                writer.writerow(r)
            f.flush()  # пишем на диск сразу — сбой не потеряет данные
            total += len(fresh)

            last_year = fresh[-1]["year"]
            print(f"page/{page}: +{len(fresh)} поездок, всего {total}, "
                  f"дошли до {last_year} года")
            time.sleep(1.5)

    print(f"\nГотово: {total} поездок в trips.csv")

if __name__ == "__main__":
    main()