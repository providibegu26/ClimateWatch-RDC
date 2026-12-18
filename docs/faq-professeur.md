# Questions probables du professeur

**Pourquoi NASA POWER et pas des stations locales ?**  
Les séries stationnelles longues, homogènes et ouvertes sont rares en RDC. POWER fournit une couverture quotidienne depuis 1981 pour plusieurs villes. Ce sont des produits grillés, documentés comme tels.

**Pourquoi DuckDB en local alors que le guide parle de BigQuery ?**  
BigQuery reste la cible cloud, provisionnée par Terraform (partition `obs_date`, clustering `city_id`). DuckDB permet de démontrer le star schema et le dashboard sans compte GCP. Le même modèle Gold est exporté en Parquet.

**Le volume est-il du Big Data ?**  
Environ 10 villes × ~16 000 jours ≈ 160 000 lignes. C'est un dataset réel, temporel et multi-villes. Le volume exact est mesuré, pas gonflé.

**Les seuils 20 mm et 32 °C sont-ils officiels ?**  
Non. Ce sont des paramètres analytiques du projet, modifiables dans le dashboard.

**Comment garantir l'idempotence ?**  
Clé métier `city_id + obs_date`. Une relance remplace la partition, sans doublon.

**Que se passe-t-il si l'API POWER est indisponible ?**  
Timeout, retries avec backoff, journalisation, échec explicite. Pas de données inventées.
