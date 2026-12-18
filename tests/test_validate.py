import pandas as pd
import pytest

from ingestion.validate import ValidationError, payload_to_frame

CITY = {
    "city_id": "KIN",
    "city_name": "Kinshasa",
    "province": "Kinshasa",
    "latitude": -4.3233,
    "longitude": 15.3081,
    "source_point_id": "POWER-KIN",
}


def _payload(**overrides):
    base = {
        "T2M": {"20240101": 26.0, "20240102": -999.0},
        "T2M_MAX": {"20240101": 30.0, "20240102": 29.0},
        "T2M_MIN": {"20240101": 22.0, "20240102": 21.0},
        "PRECTOTCORR": {"20240101": 1.2, "20240102": 0.0},
        "RH2M": {"20240101": 80.0, "20240102": 81.0},
        "WS10M": {"20240101": 1.1, "20240102": 1.0},
    }
    base.update(overrides)
    return {"properties": {"parameter": base}, "header": {"time_standard": "LST", "fill_value": -999.0}}


def test_fill_value_becomes_null_not_dropped():
    frame, stats = payload_to_frame(_payload(), CITY, "batch", "2026-12-18T00:00:00Z")
    assert stats["validated_rows"] == 2
    assert pd.isna(frame.loc[frame["obs_date"] == "2024-01-02", "temperature_avg"]).all()
    assert stats["rows_with_missing_values"] == 1


def test_inconsistent_temperatures_are_rejected():
    payload = _payload(T2M_MAX={"20240101": 20.0, "20240102": 29.0})
    frame, stats = payload_to_frame(payload, CITY, "batch", "2026-12-18T00:00:00Z")
    assert stats["rejected_rows"] == 1
    assert "2024-01-01" not in set(frame["obs_date"])


def test_missing_parameter_raises():
    payload = _payload()
    del payload["properties"]["parameter"]["WS10M"]
    with pytest.raises(ValidationError):
        payload_to_frame(payload, CITY, "batch", "2026-12-18T00:00:00Z")
