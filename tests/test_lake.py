import pandas as pd

from ingestion.lake import write_bronze


def test_bronze_write_is_idempotent(tmp_path, monkeypatch):
    monkeypatch.setenv("CLIMATEWATCH_DATA_DIR", str(tmp_path))
    frame = pd.DataFrame(
        [
            {
                "obs_date": "2024-01-01",
                "city_id": "KIN",
                "city_name": "Kinshasa",
                "province": "Kinshasa",
                "latitude": -4.32,
                "longitude": 15.31,
                "source_point_id": "POWER-KIN",
                "temperature_avg": 26.0,
                "temperature_max": 30.0,
                "temperature_min": 22.0,
                "precipitation": 1.0,
                "humidity": 80.0,
                "wind_speed": 1.2,
                "source": "NASA POWER Daily API",
                "api_parameters": "T2M",
                "batch_id": "b1",
                "ingestion_timestamp": "t1",
                "time_standard": "LST",
                "fill_value": -999.0,
            }
        ]
    )
    write_bronze(frame)
    write_bronze(frame)
    files = list((tmp_path / "lake").rglob("*.parquet"))
    assert len(files) == 1
    out = pd.read_parquet(files[0])
    assert len(out) == 1
