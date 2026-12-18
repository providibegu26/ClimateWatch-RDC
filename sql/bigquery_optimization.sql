-- Requêtes de contrôle BigQuery (à exécuter après chargement Gold)
-- 1. Filtre temporel + ville : doit bénéficier du partitionnement obs_date et du clustering city_id
SELECT city_id, obs_date, temperature_avg, precipitation
FROM `PROJECT.climatewatch_rdc.fact_climate`
WHERE obs_date BETWEEN '2020-01-01' AND '2020-12-31'
  AND city_id = 'KIN';

-- 2. Comparer les octets traités dans INFORMATION_SCHEMA.JOBS après exécution.
-- Ne pas revendiquer d'économie de coût sans ces statistiques.
