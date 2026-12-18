# Architecture ClimateWatch RDC

```mermaid
flowchart LR
  API[NASA POWER Daily API] --> ING[ingestion Python]
  ING --> BRZ[Bronze Parquet local / GCS]
  BRZ --> TR[Transform DuckDB / dbt]
  TR --> GLD[Gold Star Schema]
  GLD --> BI[Dashboard Streamlit]
  AF[Airflow DAG] --> ING
  TF[Terraform] --> GCS[Bucket GCS]
  TF --> BQ[Dataset BigQuery]
```

## Grain
Une ligne = une ville × un jour (`city_id`, `obs_date`).

## Star schema
- `dim_city` : ville, province, coordonnées vérifiées
- `dim_date` : calendrier
- `fact_climate` : mesures quotidiennes + flags analytiques
- `mart_monthly_climate` : KPIs mensuels

## Partitionnement / clustering (cible BigQuery)
- Partition : `obs_date` (filtres temporels du dashboard)
- Clustering : `city_id` (filtres et groupements par ville)

## Chemin local vs cloud
Sans compte GCP, le projet s'exécute en local : Parquet + DuckDB + dbt-duckdb + Streamlit.
Avec GCP : Terraform crée bucket + dataset + table partitionnée ; `CLIMATEWATCH_TARGET=gcp` active l'upload GCS.
