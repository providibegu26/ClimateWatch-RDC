#!/usr/bin/env python3
"""Enchaîne ingestion + transformation Gold. Utilisé par Make et par le DAG Airflow."""
from ingestion.pipeline import run as ingest
from ingestion.transform import run as transform


def main() -> None:
    ingest_report = ingest()
    transform_report = transform()
    print({"ingest": ingest_report["rows"], "gold": transform_report["fact_rows"]})


if __name__ == "__main__":
    main()
