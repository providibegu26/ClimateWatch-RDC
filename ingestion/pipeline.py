"""Pipeline d'ingestion : extract → validate → bronze Parquet → journal de run."""
from __future__ import annotations

import json
import logging
import time
import uuid
from datetime import datetime, timezone

import pandas as pd
import requests

from ingestion.lake import write_bronze
from ingestion.nasa_power import fetch_city
from ingestion.settings import data_dir, date_window, load_cities, load_parameters
from ingestion.validate import payload_to_frame

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("climatewatch.pipeline")


def run() -> dict:
    t0 = time.perf_counter()
    cfg = load_parameters()
    cities = load_cities()
    start, end = date_window(cfg)
    batch_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    ingested_at = datetime.now(timezone.utc).isoformat()
    session = requests.Session()
    frames = []
    city_stats = []

    raw_dir = data_dir() / "raw" / batch_id
    raw_dir.mkdir(parents=True, exist_ok=True)

    for city in cities.to_dict(orient="records"):
        log.info("Extraction %s (%s, %s)", city["city_id"], city["latitude"], city["longitude"])
        payload = fetch_city(city["latitude"], city["longitude"], start, end, session=session)
        (raw_dir / f"{city['city_id']}.json").write_text(json.dumps(payload), encoding="utf-8")
        frame, stats = payload_to_frame(payload, city, batch_id, ingested_at)
        stats["city_id"] = city["city_id"]
        city_stats.append(stats)
        frames.append(frame)

    bronze = pd.concat(frames, ignore_index=True)
    bronze = bronze.drop_duplicates(subset=["city_id", "obs_date"], keep="last")
    paths = write_bronze(bronze)

    quality_dir = data_dir() / "quality"
    quality_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "batch_id": batch_id,
        "start": start,
        "end": end,
        "cities": len(cities),
        "rows": int(len(bronze)),
        "files_written": [str(p) for p in paths],
        "city_stats": city_stats,
        "duration_seconds": round(time.perf_counter() - t0, 2),
        "source": "NASA POWER Daily API",
        "note": "Données grillées / produits d'analyse, pas des stations locales.",
    }
    (quality_dir / f"ingest_{batch_id}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (quality_dir / "latest_ingest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    log.info("Ingestion terminée : %s lignes, %s fichiers, %.1fs", report["rows"], len(paths), report["duration_seconds"])
    return report


if __name__ == "__main__":
    run()
