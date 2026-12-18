# Plan de screencast (5–10 min)

1. Problématique et source NASA POWER (30 s)
2. `make ingest` : logs, 10 villes, volume réel (1 min 30)
3. Fichiers Parquet `data/lake/bronze/...` (45 s)
4. `make transform` puis tables Gold DuckDB (1 min)
5. `make dbt-run && make dbt-test` (1 min)
6. Dashboard : filtres, série temporelle, comparaison villes, événements (2 min)
7. Terraform : `main.tf` bucket + BigQuery partition/clustering (1 min) — montrer `terraform plan` si un projet GCP est disponible
8. Limites : données grillées, seuils analytiques, pas d'alerte officielle (45 s)
