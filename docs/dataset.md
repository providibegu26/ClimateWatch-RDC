# Fiche dataset — NASA POWER Daily

- **Source :** NASA POWER, Daily Point API  
  https://power.larc.nasa.gov/docs/services/api/temporal/daily/
- **Vérification :** 18 décembre 2026, API v2.10.6
- **Nature :** données d'analyse / grille (MERRA-2 pour l'historique, GEOS-IT en quasi temps réel). Ce ne sont **pas** des mesures de stations météo locales.
- **Résolution spatiale :** grille native POWER (documentation : 0,5° × 0,5° pour le catalogue)
- **Résolution temporelle :** quotidienne, time standard LST
- **Période disponible :** 1981-01-01 jusqu'au quasi temps réel. Au 18/12/2026, les 16–18 décembre renvoyaient encore le fill value `-999`.
- **Fill value :** `-999.0` → converti en NULL, jamais imputé
- **Licence / conditions :** données NASA POWER, usage soumis aux conditions NASA POWER ; citer la source

## Variables vérifiées

| Paramètre | Champ | Unité |
|---|---|---|
| T2M | temperature_avg | °C |
| T2M_MAX | temperature_max | °C |
| T2M_MIN | temperature_min | °C |
| PRECTOTCORR | precipitation | mm/day |
| RH2M | humidity | % |
| WS10M | wind_speed | m/s |

## Couverture
10 villes / provinces de RDC, coordonnées issues de Wikipedia *Cities of the DRC* (consultation 2026).

## Volume
Volume mesuré le 18 décembre 2026 : **167 880 observations** (10 × 16 788), période 1981-01-01 → 2026-12-18. 30 lignes NRT (16–18 décembre) sont conservées avec NULL. Aucune observation n'est dupliquée pour gonfler le dataset.

## Limites
- Un point POWER n'est pas le centre-ville instrumenté.
- Les jours NRT incomplets sont exclus via le fill value.
- Les seuils 20 mm/jour et 32 °C sont des paramètres d'analyse du projet.
