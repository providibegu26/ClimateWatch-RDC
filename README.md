# ClimateWatch RDC

Plateforme Big Data d'analyse climatique et de détection de conditions météorologiques à risque en République démocratique du Congo.

**Capstone Big Data Analytics — Master 1, UPC / FASI — 2026**  
Assistance IA utilisée pour produire le code ; l'étudiant doit comprendre, tester et pouvoir modifier chaque module.

## Problématique

Comment une plateforme Big Data peut-elle analyser l'évolution des paramètres climatiques en RDC, comparer les tendances entre zones et identifier les périodes présentant des conditions météorologiques potentiellement à risque, afin d'appuyer la prise de décision ?

ClimateWatch RDC **n'est pas** un système officiel d'alerte, de prévision ou de prévention des inondations.

## Dataset

Source : [NASA POWER Daily API](https://power.larc.nasa.gov/docs/services/api/temporal/daily/), vérifiée le 18 décembre 2026 (API v2.10.6).

- Nature : produits grillés / assimilés (MERRA-2, GEOS-IT), **pas** des stations locales
- Période : 1981-01-01 → quasi temps réel ; les jours encore à `-999` sont traités comme manquants
- 10 villes : Kinshasa, Lubumbashi, Kisangani, Goma, Mbuji-Mayi, Matadi, Kananga, Bukavu, Kolwezi, Bunia
- Variables : `T2M`, `T2M_MAX`, `T2M_MIN`, `PRECTOTCORR`, `RH2M`, `WS10M`
- Fiche complète : `docs/dataset.md`

Volume mesuré le 18 décembre 2026 après ingestion réelle : **167 880 lignes** (10 villes × 16 788 jours, du 1981-01-01 au 2026-12-18). 30 lignes (16–18 décembre 2026, 10 villes) ont des valeurs manquantes NRT (`-999` → NULL). Aucune duplication artificielle.

## Architecture

Voir `docs/architecture.md`.

Chemin **réellement exécutable sans cloud** (celui de cette machine) :

`NASA POWER → Python (retries, validation) → Bronze Parquet local → DuckDB Gold / dbt-duckdb → Streamlit`

Chemin **cloud** (nécessite GCP, Terraform, Docker) :

`Terraform → GCS + BigQuery` · `Airflow DAG` · `dbt` · dashboard

Docker, Terraform et gcloud n'étaient pas installés sur la machine de génération. Les fichiers IaC, DAG et Compose sont fournis ; leur exécution cloud reste une étape manuelle documentée dans `docs/gcp.md`.

## Installation (clone vierge)

Prérequis : Python 3.11+, `make`.

```bash
git clone <url-du-depot> ClimateWatch-RDC
cd ClimateWatch-RDC
make setup
source .venv/bin/activate
make pipeline
make test
make dashboard
```

Dashboard : http://localhost:8501

## Commandes Make

| Commande | Effet |
|---|---|
| `make setup` | venv + dépendances |
| `make ingest` | extraction NASA POWER + bronze Parquet |
| `make transform` | silver/gold DuckDB |
| `make pipeline` | ingest + transform |
| `make dbt-run` | modèles dbt |
| `make dbt-test` | tests dbt |
| `make dashboard` | Streamlit |
| `make test` | pytest |
| `make up` / `make down` | Airflow via Docker Compose (Docker requis) |
| `make clean` | supprime les données générées |

## KPIs

- Température moyenne mensuelle, Tmax, cumul mensuel de pluie
- Jours de fortes précipitations (seuil analytique 20 mm/jour, configurable)
- Jours de chaleur (Tmax ≥ 32 °C, configurable)
- Comparaison inter-villes
- Anomalie vs baseline 1991–2020

Les mois/années incomplets sont flaggés (`month_complete`, `year_complete`). Les valeurs manquantes restent NULL.

## Saisons

Convention documentée, non uniforme sur tout le pays :
- Kinshasa / Matadi : 4 saisons de l'ouest
- Nord équatorial (|lat| < 2) : MAM / JJA / SON / DJF
- Autres villes du sud : saison des pluies (oct–avr) / saison sèche (mai–sep)

## Sécurité

- Aucun secret dans le dépôt
- Copier `.env.example` vers `.env`
- Ne jamais committer de JSON de service account

## Tests

```bash
make test
make dbt-test
```

Les tests unitaires utilisent des payloads fictifs, séparés des données NASA réelles.

## Limites

- Données POWER ≠ observations de stations
- Seuils analytiques non officiels
- Pas de prévision
- Intégration GCP/Airflow à exécuter sur une machine équipée

## Attribution

- NASA POWER / NASA Langley Research Center
- Coordonnées des villes : Wikipedia, *Cities of the Democratic Republic of the Congo*
- Bibliothèques : pandas, pyarrow, DuckDB, dbt, Streamlit, Plotly, FastAPI non utilisé
- Code généré avec assistance IA, à auditer par l'étudiant
