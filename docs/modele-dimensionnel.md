# Modèle dimensionnel

Grain de `fact_climate` : 1 ville × 1 jour.

| Table | Rôle |
|---|---|
| dim_city | Dimension ville |
| dim_date | Dimension calendrier |
| fact_climate | Faits quotidiens |
| mart_monthly_climate | Agrégats mensuels |
| mart_yearly_climate | Agrégats annuels (années complètes pour les tendances) |
| mart_anomalies | Écart à la baseline mensuelle 1991–2020 |
| mart_coverage | Couverture et dernière ingestion |

Lineage : bronze_climate → silver_climate / stg_climate → int_climate_clean → dim_* + fact_climate → marts → dashboard.
