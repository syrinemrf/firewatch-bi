<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo_sombre.svg">
    <img src="docs/logo.svg" alt="FireWatch BI" width="460">
  </picture>
</p>

<p align="center"><b>Observatoire décisionnel des feux de végétation et de la météo dans le nord de la Tunisie</b><br>
Talend Open Studio · PostgreSQL (Neon) · Streamlit · FireSpreadNet (U-Net + Attention) · GitHub Actions</p>

---

## En bref

FireWatch BI réunit trois familles de données dans un entrepôt en constellation :

| Fait | Contenu | Source |
|---|---|---|
| `F_DETECTION` | détections de feux actifs (VIIRS 375 m) | NASA FIRMS, archive et temps quasi réel |
| `F_METEO_JOUR` | météo quotidienne par zone, **Indice de Danger FireWatch (IDF)** | Open-Meteo (ERA5, prévisions ECMWF) |
| `F_SIMULATION_PAS` | propagation simulée jour par jour et valeurs SHAP | modèle FireSpreadNet |

Toute l'extraction, le nettoyage et le calcul des mesures sont réalisés dans **Talend** (tMap et routine Java `FireRoutines`).
Le job `J4_regles` recalcule les règles métier en SQL et journalise l'écart dans `ops.controle_qualite`.

## Innovation : l'Indice de Danger FireWatch

Probabilité qu'au moins un feu soit détecté dans une zone un jour donné, calibrée sur 2024-2025 et évaluée sur 2026
(année jamais vue). Le modèle est une régression logistique explicable exactement : chaque prévision est décomposée en
contributions (chaleur, air sec, vent, saison, zone) stockées dans l'entrepôt. Détails : `recherche/`.

## Architecture déployée (gratuite)

```
GitHub Actions (toutes les 3 h)          Neon (PostgreSQL)            Streamlit Community Cloud
  J_TEMPS_REEL exporté de Talend  ───▶   stg ─▶ dwh (constellation)  ───▶  tableau de bord (6 pages)
  NASA FIRMS + Open-Meteo                ops (lots, rejets, contrôles)
```

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `talend/` | sources des jobs Talend (J0 à J5, J_PIPELINE, J_TEMPS_REEL), routine, contexte, captures |
| `etl/` | job `J_TEMPS_REEL` exporté (exécutable Java autonome) |
| `data/` | fichiers sources et fichiers d'état mis à jour par la chaîne |
| `sql/` | scripts de création des schémas, vues et contrôles |
| `base/` | sauvegarde initiale de l'entrepôt (pour initialiser Neon) |
| `dashboard/` | application Streamlit |
| `recherche/` | calibration et évaluation de l'IDF |
| `simulation/` | inférence FireSpreadNet et explications SHAP |

## Mise en service

1. Secrets du dépôt (*Settings > Secrets and variables > Actions*) : `NEON_URL` et `NASA_FIRMS_KEY`.
2. *Actions > Initialisation de la base Neon > Run workflow* (taper `INITIALISER`).
3. *Actions > Chaîne temps réel (Talend) > Run workflow* : ensuite automatique toutes les 3 heures.
4. Streamlit Community Cloud : fichier principal `dashboard/app.py`, secret `db_url = "postgresql://..."`.

## Auteures

Syrine Maaref et Dorra Trabelsi — cycle ingénieur, spécialité Business Intelligence, IT Business School (ITBS), Nabeul.
Encadrante : Dr Kaouther Ben Ali.
