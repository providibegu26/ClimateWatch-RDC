"""Construction Silver/Gold dans DuckDB (chemin local) à partir du bronze Parquet.

Le dashboard lit uniquement les tables Gold. Les transformations métier vivent ici
et dans dbt, pas dans Streamlit.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

import duckdb

from ingestion.lake import bronze_root
from ingestion.settings import data_dir, duckdb_path, load_parameters

log = logging.getLogger("climatewatch.transform")

# Convention de saison documentée, distincte selon le régime climatique.
# Nord équatorial (|lat| < 2) : deux saisons des pluies, libellés MAM / SON / JJA / DJF.
# Sud tropical : saison des pluies (oct–avr) / saison sèche (mai–sep).
# Ouest (Kinshasa, Matadi) : grande saison des pluies, petite saison sèche, petite saison des pluies, grande saison sèche.
SEASON_SQL = """
CASE
  WHEN abs(c.latitude) < 2 THEN
    CASE
      WHEN month(d.date_value) IN (3,4,5) THEN 'MAM_pluies'
      WHEN month(d.date_value) IN (6,7,8) THEN 'JJA_relative_seche'
      WHEN month(d.date_value) IN (9,10,11) THEN 'SON_pluies'
      ELSE 'DJF_transition'
    END
  WHEN c.city_id IN ('KIN', 'MAT') THEN
    CASE
      WHEN month(d.date_value) IN (10,11,12) THEN 'grande_saison_pluies'
      WHEN month(d.date_value) IN (1,2) THEN 'petite_saison_seche'
      WHEN month(d.date_value) IN (3,4,5) THEN 'petite_saison_pluies'
      ELSE 'grande_saison_seche'
    END
  ELSE
    CASE
      WHEN month(d.date_value) IN (10,11,12,1,2,3,4) THEN 'saison_pluies'
      ELSE 'saison_seche'
    END
END
"""


def connect() -> duckdb.DuckDBPyConnection:
    path = duckdb_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(path))


def run() -> dict:
    cfg = load_parameters()
    rain = float(cfg["analytics"]["heavy_rain_mm"])
    hot = float(cfg["analytics"]["hot_day_tmax_c"])
    base_start = int(cfg["analytics"]["baseline_start_year"])
    base_end = int(cfg["analytics"]["baseline_end_year"])
    anomaly = float(cfg["analytics"]["anomaly_temp_c"])
    bronze_glob = str(bronze_root() / "year=*" / "month=*" / "part-*.parquet")

    con = connect()
    con.execute("CREATE SCHEMA IF NOT EXISTS gold")
    con.execute(
        f"""
        CREATE OR REPLACE TABLE bronze_climate AS
        SELECT * FROM read_parquet('{bronze_glob}', hive_partitioning=false)
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TABLE silver_climate AS
        SELECT
            CAST(obs_date AS DATE) AS obs_date,
            city_id,
            city_name,
            province,
            latitude,
            longitude,
            source_point_id,
            temperature_avg,
            temperature_max,
            temperature_min,
            precipitation,
            humidity,
            wind_speed,
            source,
            ingestion_timestamp,
            batch_id,
            CASE WHEN temperature_avg IS NULL OR temperature_max IS NULL OR temperature_min IS NULL
                      OR precipitation IS NULL OR humidity IS NULL OR wind_speed IS NULL
                 THEN TRUE ELSE FALSE END AS has_missing
        FROM bronze_climate
        WHERE obs_date IS NOT NULL AND city_id IS NOT NULL
        QUALIFY row_number() OVER (PARTITION BY city_id, obs_date ORDER BY ingestion_timestamp DESC) = 1
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TABLE gold.dim_city AS
        SELECT
            row_number() OVER (ORDER BY city_id) AS city_key,
            city_id, city_name, province, latitude, longitude, source_point_id
        FROM (SELECT DISTINCT city_id, city_name, province, latitude, longitude, source_point_id FROM silver_climate)
        """
    )
    # season_label dépend de la ville : il est porté par fact_climate, pas par dim_date.
    con.execute(
        """
        CREATE OR REPLACE TABLE gold.dim_date AS
        SELECT
            CAST(strftime(obs_date, '%Y%m%d') AS INTEGER) AS date_key,
            obs_date AS date_value,
            day(obs_date) AS day,
            month(obs_date) AS month,
            quarter(obs_date) AS quarter,
            year(obs_date) AS year
        FROM (SELECT DISTINCT obs_date FROM silver_climate)
        """
    )
    con.execute(
        f"""
        CREATE OR REPLACE TABLE gold.fact_climate AS
        SELECT
            d.date_key,
            c.city_key,
            s.obs_date,
            s.city_id,
            s.temperature_avg,
            s.temperature_max,
            s.temperature_min,
            s.precipitation,
            s.humidity,
            s.wind_speed,
            s.source,
            s.ingestion_timestamp,
            s.has_missing,
            {SEASON_SQL} AS season_label,
            CASE WHEN s.precipitation IS NOT NULL AND s.precipitation >= {rain} THEN 1 ELSE 0 END AS is_heavy_rain,
            CASE WHEN s.temperature_max IS NOT NULL AND s.temperature_max >= {hot} THEN 1 ELSE 0 END AS is_hot_day
        FROM silver_climate s
        JOIN gold.dim_city c ON c.city_id = s.city_id
        JOIN gold.dim_date d ON d.date_value = s.obs_date
        """
    )
    con.execute(
        f"""
        CREATE OR REPLACE TABLE gold.mart_monthly_climate AS
        SELECT
            city_key,
            city_id,
            year(obs_date) AS year,
            month(obs_date) AS month,
            avg(temperature_avg) AS avg_temp,
            max(temperature_max) AS max_temp,
            sum(precipitation) AS rainfall_total,
            sum(is_heavy_rain) AS extreme_rain_days,
            sum(is_hot_day) AS hot_days,
            count(*) AS n_days,
            sum(CASE WHEN has_missing THEN 1 ELSE 0 END) AS n_missing_days,
            CASE WHEN count(*) >= 28 THEN TRUE ELSE FALSE END AS month_complete
        FROM gold.fact_climate
        GROUP BY 1,2,3,4
        """
    )
    con.execute(
        f"""
        CREATE OR REPLACE TABLE gold.mart_yearly_climate AS
        SELECT
            city_key,
            city_id,
            year(obs_date) AS year,
            avg(temperature_avg) AS avg_temp,
            max(temperature_max) AS max_temp,
            sum(precipitation) AS rainfall_total,
            sum(is_heavy_rain) AS extreme_rain_days,
            sum(is_hot_day) AS hot_days,
            count(*) AS n_days,
            CASE WHEN count(*) >= 360 THEN TRUE ELSE FALSE END AS year_complete
        FROM gold.fact_climate
        GROUP BY 1,2,3
        """
    )
    con.execute(
        f"""
        CREATE OR REPLACE TABLE gold.mart_baseline_monthly AS
        SELECT
            city_id,
            month(obs_date) AS month,
            avg(temperature_avg) AS baseline_temp,
            avg(precipitation) AS baseline_precip
        FROM gold.fact_climate
        WHERE year(obs_date) BETWEEN {base_start} AND {base_end}
        GROUP BY 1,2
        """
    )
    con.execute(
        f"""
        CREATE OR REPLACE TABLE gold.mart_anomalies AS
        SELECT
            f.obs_date,
            f.city_id,
            f.city_key,
            f.temperature_avg,
            b.baseline_temp,
            f.temperature_avg - b.baseline_temp AS temp_anomaly,
            f.precipitation,
            b.baseline_precip,
            f.is_heavy_rain,
            f.is_hot_day,
            CASE
              WHEN f.temperature_avg IS NOT NULL AND b.baseline_temp IS NOT NULL
                   AND abs(f.temperature_avg - b.baseline_temp) >= {anomaly}
              THEN 1 ELSE 0
            END AS is_temp_anomaly
        FROM gold.fact_climate f
        LEFT JOIN gold.mart_baseline_monthly b
          ON b.city_id = f.city_id AND b.month = month(f.obs_date)
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TABLE gold.mart_coverage AS
        SELECT
            city_id,
            min(obs_date) AS min_date,
            max(obs_date) AS max_date,
            count(*) AS n_obs,
            sum(CASE WHEN has_missing THEN 1 ELSE 0 END) AS n_missing,
            max(ingestion_timestamp) AS last_ingestion
        FROM gold.fact_climate
        GROUP BY 1
        """
    )

    gold_dir = data_dir() / "lake" / cfg["lake"]["gold_prefix"]
    gold_dir.mkdir(parents=True, exist_ok=True)
    for table in [
        "dim_city",
        "dim_date",
        "fact_climate",
        "mart_monthly_climate",
        "mart_yearly_climate",
        "mart_anomalies",
        "mart_coverage",
    ]:
        out = gold_dir / f"{table}.parquet"
        con.execute(f"COPY gold.{table} TO '{out}' (FORMAT PARQUET)")

    stats = {
        "fact_rows": con.execute("SELECT count(*) FROM gold.fact_climate").fetchone()[0],
        "cities": con.execute("SELECT count(*) FROM gold.dim_city").fetchone()[0],
        "min_date": str(con.execute("SELECT min(obs_date) FROM gold.fact_climate").fetchone()[0]),
        "max_date": str(con.execute("SELECT max(obs_date) FROM gold.fact_climate").fetchone()[0]),
        "transformed_at": datetime.now(timezone.utc).isoformat(),
        "heavy_rain_mm": rain,
        "hot_day_tmax_c": hot,
    }
    quality = data_dir() / "quality"
    quality.mkdir(parents=True, exist_ok=True)
    (quality / "latest_transform.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    con.close()
    log.info("Transform Gold : %s lignes, %s villes", stats["fact_rows"], stats["cities"])
    return stats


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
