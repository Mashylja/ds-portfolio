import requests, re, time, csv, os

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36",
}
MONTHS = {"января": 1, "февраля": 2, "марта": 3, "апреля": 4,
          "мая": 5, "июня": 6, "июля": 7, "августа": 8,
          "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12}
DATE_RE = re.compile(
    r"(\d{1,2})\s+(января|февраля|марта|апреля|мая|июня|июля|августа|"
    r"сентября|октября|ноября|декабря)\s+(\d{4})\s+года(?:,\s*(\d{1,2}:\d{2}))?")
TIME_RE = re.compile(r"(\d{1,2}:\d{2})")

FIELDS = ["news_id", "title", "date_raw", "day", "month", "year", "time"]
OUT, PROGRESS = "news_full.csv", "progress.txt"

def extract(text):
    seg = text.split("Отдел редакции")[0]
    ms = list(DATE_RE.finditer(seg))
    if not ms:
        return None
    m = ms[-1]  # последняя дата перед «Отдел редакции» — своя
    t = TIME_RE.search(seg)
    return {"day": int(m.group(1)), "month": MONTHS[m.group(2)],
            "year": int(m.group(3)), "time": t.group(1) if t else ""}

def main():
    start_page = 1
    seen = set()
    if os.path.exists(OUT):
        seen = set(pd_read_ids())
        start_page = int(open(PROGRESS).read() or "1") + 1
        print(f"Докачка со страницы {start_page}, известных id: {len(seen)}")

    empty = 0
    total = 0
    with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if start_page == 1:
            writer.writeheader()

        for page in range(start_page, 2500):
            try:
                resp = requests.get(
                    f"http://kremlin.ru/events/president/news/page/{page}",
                    headers=HEADERS, timeout=30)
            except requests.RequestException as e:
                print(f"page/{page}: сеть — {e}, жду 15 секунд (страница сохранена)")
                time.sleep(15)
                continue

            if resp.status_code != 200:
                print(f"page/{page}: статус {resp.status_code} — конец архива")
                break

            from bs4 import BeautifulSoup
            fresh = 0
            for a in BeautifulSoup(resp.text, "html.parser").select(
                    'a[href*="/events/president/news/"]'):
                title = a.get_text(" ", strip=True)
                news_id = a["href"].rstrip("/").split("/")[-1]
                if not news_id.isdigit() or news_id in seen or not title:
                    continue
                seen.add(news_id)
                card = a.find_parent(["article", "li", "div"])
                text = card.get_text(" | ", strip=True) if card else title
                d = extract(text)
                if not d:
                    continue  # паразиты без даты не пишем
                writer.writerow({"news_id": news_id, "title": title,
                                 "date_raw": text, **d})
                fresh += 1

            f.flush()
            total += fresh
            with open(PROGRESS, "w") as pf:
                pf.write(str(page))
            print(f"page/{page}: +{fresh}, всего {total}")

            empty = empty + 1 if fresh == 0 else 0
            if empty >= 3:
                print("Три страницы подряд без дат — начало архива, стоп")
                break

            time.sleep(1.2)

    print(f"\nГотово, всего записей в файле: {total + len(seen)}")

def pd_read_ids():
    import pandas as pd
    return pd.read_csv(OUT, usecols=["news_id"])["news_id"].astype(str)

if __name__ == "__main__":
    main()