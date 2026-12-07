import json
from datetime import date
from pathlib import Path

snapshots = {
    "news_clean.csv": {
        "scraped_at": "2026-12-01",
        "source": "kremlin.ru/events/president/trips",
        "records": 31655,
    },
    "rutube_raw.jsonl": {
        "scraped_at": date.today().isoformat(),
        "source": "rutube.ru/api/video/person/43145746/",
    },
}
Path("scratch/snapshots.json").write_text(
    json.dumps(snapshots, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("Записано:", snapshots)