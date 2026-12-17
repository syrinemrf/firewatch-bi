<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo_sombre.svg">
    <img src="docs/logo.svg" alt="FireWatch BI" width="460">
  </picture>
</p>

<p align="center"><b>Observatoire décisionnel des feux de végétation et de la météo dans le nord de la Tunisie</b><br>
Talend Open Studio · PostgreSQL (Neon) · Streamlit · Power BI · FireSpreadNet (U-Net + Attention) · GitHub Actions</p>

<p align="center">
  <img src="https://img.shields.io/badge/ETL-Talend_Open_Studio_8-1a9fda?style=flat-square" alt="Talend">
  <img src="https://img.shields.io/badge/Entrepôt-PostgreSQL_16_(Neon)-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Rapport-Power_BI-F2C811?style=flat-square&logo=powerbi&logoColor=black" alt="Power BI">
  <img src="https://github.com/syrinemrf/firewatch-bi/actions/workflows/temps_reel.yml/badge.svg" alt="Chaîne temps réel">
</p>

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

## Innovations

### Indice de Danger FireWatch (IDF)

Probabilité calibrée qu'au moins un feu soit détecté dans une zone un jour donné.
Le modèle est une **régression logistique explicable** entraînée sur 2024-2025 et évaluée sur 2026 (année jamais vue) :
chaque prévision est décomposée en contributions individuelles (chaleur, air sec, vent, saison, zone) stockées dans l'entrepôt et affichées dans les tableaux de bord.
Classes de danger : très faible (< 5 %), faible, modéré (≥ 15 %), élevé (≥ 30 %), très élevé (≥ 50 %).
Détails et code de calibration : `recherche/`.

### Simulation de propagation (FireSpreadNet)

Modèle **U-Net + Attention** qui simule la surface brûlée jour après jour à partir d'un départ de feu réel et de cinq scénarios météo (observé, canicule, humide, vent fort, vent très fort).
Les **valeurs SHAP** quantifient l'effet de chaque variable sur la surface finale, rendant les prédictions interprétables.
Détails et inférence : `simulation/`.

## Architecture déployée (gratuite)

```
                                                                      Streamlit Community Cloud
GitHub Actions (toutes les 3 h)          Neon (PostgreSQL)        ┌──▶  tableau de bord (6 pages)
  J_TEMPS_REEL exporté de Talend  ───▶   stg ─▶ dwh (constellation)
  NASA FIRMS + Open-Meteo                ops (lots, rejets, contrôles)
                                                                  └──▶  Power BI Desktop (5 pages, .pbip)
Poste local (toutes les 30 min)
  Tâche planifiée Windows  ───▶  ETL local + publication Neon
```

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `talend/` | sources des jobs Talend (J0 à J5, J_PIPELINE, J_TEMPS_REEL), routine, contexte, captures |
| `etl/` | job `J_TEMPS_REEL` exporté (exécutable Java autonome) |
| `data/` | fichiers sources et fichiers d'état mis à jour par la chaîne |
| `sql/` | scripts de création des schémas, vues et contrôles |
| `base/` | sauvegarde initiale de l'entrepôt (pour initialiser Neon) |
| `dashboard/` | application Streamlit (7 pages : synthèse, prévision, temps réel, activité, simulation, qualité, à propos) |
| `powerbi/` | projet Power BI au format PBIP (5 pages, modèle TMDL, thème FireWatch), générateur Python |
| `deploy/` | scripts de déploiement local : planification Windows, publication Neon, rattrapage |
| `recherche/` | calibration et évaluation de l'IDF |
| `simulation/` | inférence FireSpreadNet et explications SHAP |
| `docs/` | documentation technique et correctifs |

## Mise en service

### Déploiement en ligne (GitHub Actions + Neon + Streamlit Cloud)

1. Secrets du dépôt (*Settings > Secrets and variables > Actions*) : `NEON_URL` et `NASA_FIRMS_KEY`.
2. *Actions > Initialisation de la base Neon > Run workflow* (taper `INITIALISER`).
3. *Actions > Chaîne temps réel (Talend) > Run workflow* : ensuite automatique toutes les 3 heures.
4. Streamlit Community Cloud : fichier principal `dashboard/app.py`, secret `db_url = "postgresql://..."`.

### Déploiement local (tâche planifiée + Power BI)

5. Placer la clé NASA dans `secrets/cle_nasa.txt` et la chaîne Neon dans `secrets/neon_url.txt`.
6. Lancer une fois `deploy/installer_planification.bat` : crée une tâche Windows qui exécute la chaîne Talend puis publie vers Neon toutes les 30 minutes.
7. Ouvrir `powerbi/FireWatchBI.pbip` dans Power BI Desktop (activer les fonctionnalités en préversion PBIP, TMDL et PBIR si demandé). Cliquer *Actualiser* et saisir les identifiants Neon.
8. Pour le rendu : *Fichier > Enregistrer sous > .pbix* (embarque les données, s'ouvre sans connexion).

## Auteures

Syrine Maaref et Dorra Trabelsi — cycle ingénieur, spécialité Business Intelligence, IT Business School (ITBS), Nabeul.
Encadrante : Dr Kaouther Ben Ali.
