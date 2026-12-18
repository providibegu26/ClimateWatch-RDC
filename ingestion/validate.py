"""Validation du schéma POWER, des dates, des unités et des plages plausibles."""
from __future__ import annotations

from datetime import datetime
from typing import Any

import pandas as pd

from ingestion.settings import load_parameters


class ValidationError(ValueError):
    pass


def payload_to_frame(payload: dict[str, Any], city: dict[str, Any], batch_id: str, ingested_at: str) -> tuple[pd.DataFrame, dict]:
    cfg = load_parameters()
    fill_value = float(cfg["api"]["fill_value"])
    series = payload["properties"]["parameter"]
    expected = list(cfg["parameters"].keys())
    missing = [p for p in expected if p not in series]
    if missing:
        raise ValidationError(f"Paramètres absents de la réponse POWER : {missing}")

    dates = sorted(series[expected[0]].keys())
    if not dates:
        raise ValidationError("Réponse POWER vide")

    rows = []
    rejected = 0
    missing_values = 0
    for day in dates:
        try:
            datetime.strptime(day, "%Y%m%d")
        except ValueError as exc:
            raise ValidationError(f"Date POWER invalide : {day}") from exc
        record = {
            "obs_date": datetime.strptime(day, "%Y%m%d").date().isoformat(),
            "city_id": city["city_id"],
            "city_name": city["city_name"],
            "province": city["province"],
            "latitude": float(city["latitude"]),
            "longitude": float(city["longitude"]),
            "source_point_id": city["source_point_id"],
            "source": "NASA POWER Daily API",
            "api_parameters": ",".join(expected),
            "batch_id": batch_id,
            "ingestion_timestamp": ingested_at,
            "time_standard": payload.get("header", {}).get("time_standard", "LST"),
            "fill_value": fill_value,
        }
        row_missing = False
        row_invalid = False
        for api_name, meta in cfg["parameters"].items():
            raw = series[api_name].get(day)
            if raw is None or float(raw) == fill_value:
                record[meta["field"]] = None
                row_missing = True
                continue
            value = float(raw)
            if value < meta["min"] or value > meta["max"]:
                row_invalid = True
                break
            record[meta["field"]] = value
        if row_invalid:
            rejected += 1
            continue
        if (
            record.get("temperature_max") is not None
            and record.get("temperature_avg") is not None
            and record["temperature_max"] < record["temperature_avg"]
        ):
            rejected += 1
            continue
        if (
            record.get("temperature_min") is not None
            and record.get("temperature_avg") is not None
            and record["temperature_min"] > record["temperature_avg"]
        ):
            rejected += 1
            continue
        if row_missing:
            missing_values += 1
        rows.append(record)

    frame = pd.DataFrame(rows)
    stats = {
        "received_days": len(dates),
        "validated_rows": int(len(frame)),
        "rejected_rows": rejected,
        "rows_with_missing_values": missing_values,
        "min_date": None if frame.empty else frame["obs_date"].min(),
        "max_date": None if frame.empty else frame["obs_date"].max(),
    }
    return frame, stats
