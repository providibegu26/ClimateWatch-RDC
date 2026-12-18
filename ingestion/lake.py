"""Écriture Parquet du Data Lake local, avec upload GCS optionnel."""
from __future__ import annotations

import logging
import os
from pathlib import Path

import pandas as pd

from ingestion.settings import data_dir, load_parameters, target

log = logging.getLogger("climatewatch.lake")


def bronze_root() -> Path:
    cfg = load_parameters()
    return data_dir() / "lake" / cfg["lake"]["bronze_prefix"]


def write_bronze(frame: pd.DataFrame) -> list[Path]:
    """Partition year=/month= ; remplacement contrôlé des partitions touchées (idempotent)."""
    if frame.empty:
        raise ValueError("Aucune ligne bronze à écrire")
    written: list[Path] = []
    work = frame.copy()
    work["year"] = work["obs_date"].str.slice(0, 4)
    work["month"] = work["obs_date"].str.slice(5, 7)
    for (year, month), part in work.groupby(["year", "month"], sort=True):
        folder = bronze_root() / f"year={year}" / f"month={month}"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"part-{year}{month}.parquet"
        incoming = part.drop(columns=["year", "month"])
        if path.exists():
            existing = pd.read_parquet(path)
            combined = pd.concat([existing, incoming], ignore_index=True)
            combined = combined.drop_duplicates(subset=["city_id", "obs_date"], keep="last")
        else:
            combined = incoming.drop_duplicates(subset=["city_id", "obs_date"], keep="last")
        combined = combined.sort_values(["city_id", "obs_date"])
        combined.to_parquet(path, index=False)
        written.append(path)
        _maybe_upload(path)
    return written


def read_bronze() -> pd.DataFrame:
    files = sorted(bronze_root().glob("year=*/month=*/part-*.parquet"))
    if not files:
        raise FileNotFoundError("Aucun fichier bronze. Lancer make ingest.")
    return pd.concat([pd.read_parquet(p) for p in files], ignore_index=True)


def _maybe_upload(path: Path) -> None:
    if target() != "gcp":
        return
    bucket_name = os.environ.get("GCS_BUCKET")
    if not bucket_name:
        raise RuntimeError("GCS_BUCKET manquant alors que CLIMATEWATCH_TARGET=gcp")
    from google.cloud import storage  # import tardif : extra cloud

    client = storage.Client()
    blob_name = str(path.relative_to(data_dir() / "lake"))
    client.bucket(bucket_name).blob(blob_name).upload_from_filename(path)
    log.info("Upload GCS gs://%s/%s", bucket_name, blob_name)
