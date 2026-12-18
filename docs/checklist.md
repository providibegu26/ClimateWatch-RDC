# Checklist de contrôle

- [x] Dataset réel NASA POWER, hors NYC Taxi
- [x] Paramètres, unités, fill value et période vérifiés le 2026-12-18
- [x] Coordonnées des 10 villes documentées
- [x] Pipeline exécuté de bout en bout le 2026-12-18 (167 880 lignes Gold)
- [x] Ingestion avec retries, logs, idempotence
- [x] Bronze Parquet
- [x] Terraform GCS + BigQuery (fichiers ; apply manuel si GCP disponible)
- [x] Partitionnement et clustering déclarés
- [x] Star schema + tests dbt : 6 modèles OK, 14 tests PASS (2026-12-18)
- [x] Dashboard Streamlit avec filtres, vue temporelle et catégorielle
- [x] Pas de secret dans le dépôt
- [x] README + Makefile
- [ ] Vidéo 5–10 min (à enregistrer par l'étudiant, plan dans `docs/screencast.md`)
- [ ] Dépôt Git public (à publier par l'étudiant)
