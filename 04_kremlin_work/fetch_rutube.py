import requests, re, time, json
from pathlib import Path

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
}

LINK_RX = re.compile(r"kremlin\.ru/events/president/(\w+)/(\d+)")

url = "https://rutube.ru/api/video/person/43145746/"
out = Path("scratch/rutube_raw.jsonl")
n = 0

with out.open("w", encoding="utf-8") as f:
    while url:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=30)
        except requests.RequestException as e:
            print(f"ошибка: {e}, пауза 15 сек")
            time.sleep(15)
            continue
        if resp.status_code != 200:
            print(f"status {resp.status_code}, пауза 15 сек")
            time.sleep(15)
            continue

        data = resp.json()
        if n == 0:  # однажды: какие вообще есть поля у видео
            print("поля видео:", sorted(data["results"][0].keys()))

        for v in data.get("results", []):
            desc = v.get("description") or ""
            links = LINK_RX.findall(desc)
            f.write(json.dumps({
                "video_id": v.get("id"),
                "title": v.get("title"),
                "duration": v.get("duration"),
                "published": v.get("publication_ts") or v.get("created_ts"),
                "kremlin_links": [f"{cat}/{i}" for cat, i in links],
                "scraped_at": time.strftime("%Y-%m-%d"),
            }, ensure_ascii=False) + "\n")
            n += 1

        print(f"страница {data.get('page')}/{data.get('num_pages')} — собрано {n}")
        url = data.get("next")          # API сам даёт ссылку на следующую
        time.sleep(2)                   # вежливость по отношению к чужому API

print(f"\nГотово: {n} видео")