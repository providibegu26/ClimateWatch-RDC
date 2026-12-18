"""Chargement de la configuration (villes, paramètres, variables d'environnement)."""
from __future__ import annotations

import os
from datetime import date
from pathlib import Path

import pandas as pd
import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def data_dir() -> Path:
    return Path(os.environ.get("CLIMATEWATCH_DATA_DIR", ROOT / "data")).resolve()


def duckdb_path() -> Path:
    return Path(os.environ.get("CLIMATEWATCH_DUCKDB", data_dir() / "warehouse" / "climatewatch.duckdb")).resolve()


def target() -> str:
    return os.environ.get("CLIMATEWATCH_TARGET", "local").strip().lower()


def load_cities() -> pd.DataFrame:
    cities = pd.read_csv(ROOT / "config" / "cities.csv")
    required = {"city_id", "city_name", "province", "latitude", "longitude", "source_point_id"}
    missing = required - set(cities.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes dans cities.csv : {sorted(missing)}")
    if cities["city_id"].duplicated().any():
        raise ValueError("city_id dupliqué dans cities.csv")
    return cities


def load_parameters() -> dict:
    with open(ROOT / "config" / "parameters.yaml", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def date_window(cfg: dict | None = None) -> tuple[str, str]:
    cfg = cfg or load_parameters()
    start = os.environ.get("POWER_START_DATE") or cfg["api"]["start_date"]
    end = os.environ.get("POWER_END_DATE") or cfg["api"].get("end_date") or date.today().strftime("%Y%m%d")
    return start, end
