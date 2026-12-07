import requests, re, time, json, random
from pathlib import Path

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
           "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

ITEM_RX = re.compile(
    r'href="(/events/president/(\w+)/(\d+)/videos)"[\s\S]{0,2000}?'
    r'<time class="media__published" datetime="(\d{4}-\d{2}-\d{2})"[\s\S]{0,300}?'
    r'Видео,\s*([^<\n]+)',
)

out = Path("scratch/multimedia_raw.jsonl")

# --- дозапуск: читаем собранное, подрезаем возможную обрезанную строку ---
done_pages = set()
if out.exists():
    lines = out.read_text(encoding="utf-8").splitlines()
    while lines and not lines[-1].strip().endswith("}"):
        lines.pop()
    out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    done_pages = {int(m) for m in re.findall(r'"page": (\d+)', out.read_text(encoding="utf-8"))}
    print(f"Уже собрано страниц: {len(done_pages)}, осталось: {692 - len(done_pages)}")
else:
    print("Файл не найден, начинаем с нуля")


def parse_duration(s):
    s = s.strip()
    h = re.search(r"(\d+)\s*ч", s)
    m = re.search(r"(\d+)\s*мин", s)
    sec = re.search(r"(\d+)\s*сек", s)
    return ((int(h.group(1)) * 3600 if h else 0)
            + (int(m.group(1)) * 60 if m else 0)
            + (int(sec.group(1)) if sec else 0)) or None

n_records = 0
n_403_total = 0
consecutive_403 = 0
MAX_CONSECUTIVE_403 = 4      # 4 подряд с паузами — бан ещё активен, гасим чисто

with out.open("a", encoding="utf-8") as f:
    for page in range(692, 0, -1):          # от старых к новым
        if page in done_pages:
            continue

        url = f"http://kremlin.ru/multimedia/video/page/{page}"
        try:
            r = requests.get(url, headers=headers, timeout=30)
        except requests.RequestException as e:
            print(f"page {page}: {type(e).__name__}, пауза 60 сек")
            time.sleep(60)
            continue

        if r.status_code == 403:
            consecutive_403 += 1
            n_403_total += 1
            print(f"page {page}: 403, охлаждение 90 сек ({consecutive_403}-е подряд)")
            if consecutive_403 >= MAX_CONSECUTIVE_403:
                print("Блокировка ещё активна. Останавливаюсь — прогресс сохранён, "
                      "перезапустите позже (страницы 403 в done_pages не попали).")
                break
            time.sleep(90)
            continue

        if r.status_code != 200:
            print(f"page {page}: status {r.status_code}")
            continue

        consecutive_403 = 0
        n = 0
        for href, sec, nid, date_iso, dur in ITEM_RX.findall(r.text):
            f.write(json.dumps({
                "page": page, "news_id": nid, "section": sec,
                "date": date_iso, "duration_raw": dur.strip(),
                "duration_s": parse_duration(dur),
            }, ensure_ascii=False) + "\n")
            n += 1
        f.flush()
        n_records += n
        print(f"page {page}: {n} видео")
        time.sleep(4 + random.uniform(0, 4))   # 4–8 сек, джиттер

print(f"\nГотово за этот запуск: страниц с данными, записей: {n_records}, "
      f"ответов 403: {n_403_total}")