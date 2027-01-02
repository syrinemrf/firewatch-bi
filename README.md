<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo_sombre.svg">
    <img src="docs/logo.svg" alt="FireWatch BI" width="460">
  </picture>
</p>

<p align="center"><b>Observatoire décisionnel des feux de végétation et de la météo dans le nord de la Tunisie</b><br>
Talend Open Studio · Apache Kafka · PostgreSQL (Neon) · Power BI · GitHub Actions</p>

<p align="center">
  <img src="https://img.shields.io/badge/ETL-Talend_Open_Studio_8-1F3A5F?style=flat-square" alt="Talend">
  <img src="https://img.shields.io/badge/Flux-Apache_Kafka-8E5EA2?style=flat-square&logo=apachekafka&logoColor=white" alt="Kafka">
  <img src="https://img.shields.io/badge/Entrepôt-PostgreSQL_(Neon)-3B7E8C?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Restitution-Power_BI-B4441B?style=flat-square" alt="Power BI">
  <img src="https://github.com/syrinemrf/firewatch-bi/actions/workflows/temps_reel.yml/badge.svg" alt="Chaîne temps réel">
</p>

<p align="center">
  <a href="https://app.powerbi.com/view?r=eyJrIjoiYTQ1OTFjODctY2ZiMi00N2I0LWEwNDctZDFlMzAyMjUyYjA4IiwidCI6ImE2MmVlN2M0LWVkMmQtNDk5MS1iNGI4LTMxMjBlODMzM2UxMSJ9"><img src="rapport/sources/img/powerbi/pbi_accueil.png" alt="Page d'accueil du tableau de bord : risque de feu des six zones sur une image satellite" width="900"></a>
</p>
<p align="center"><b><a href="https://app.powerbi.com/view?r=eyJrIjoiYTQ1OTFjODctY2ZiMi00N2I0LWEwNDctZDFlMzAyMjUyYjA4IiwidCI6ImE2MmVlN2M0LWVkMmQtNDk5MS1iNGI4LTMxMjBlODMzM2UxMSJ9">Ouvrir le tableau de bord en ligne</a></b> · <a href="#tableaux-de-bord-power-bi">Voir toutes les pages</a> · <a href="rapport/Rapport_FireWatch_BI.pdf">Lire le rapport (PDF)</a></p>

---

## En bref

FireWatch BI réunit dans un entrepôt en constellation les feux détectés par trois satellites, la météo observée et prévue de six zones du nord tunisien, et des simulations de propagation. Tout est intégré par **Talend** ; la restitution se fait dans **Power BI**.

| Fait | Contenu | Source |
|---|---|---|
| `F_DETECTION` | détections de feux actifs VIIRS 375 m (Suomi NPP, NOAA-20, NOAA-21) | NASA FIRMS, archive et temps quasi réel |
| `F_METEO_JOUR` | météo quotidienne par zone et **Indice de Danger FireWatch (IDF)**, jusqu'à J+7 | Open-Meteo (ERA5, prévisions ECMWF) |
| `F_PREVISION_IDF` | chaque prévision de l'indice, par zone, jour visé et jour d'émission | calculée par Talend, archivée à chaque passage |
| `F_SIMULATION_PAS` | propagation simulée jour par jour et valeurs SHAP | modèle U-Net + Attention (projet antérieur) |

Chiffres au 26/12/2026 : 17 024 détections (11 253 retenues), 6 588 jours-zone de météo, 49 110 prévisions archivées, contrôles croisés Java / SQL sans aucun écart.

## L'innovation : un indice de danger qui se vérifie lui-même

L'IDF annonce, pour chaque zone et chaque jour jusqu'à **sept jours à l'avance**, la probabilité qu'un feu soit détecté. Il combine trois sources de l'entrepôt : la saison propre à chaque zone, la météo (température maximale, humidité minimale) et l'activité récente vue par satellite. Il est calculé dans le tMap du job `J3` par la routine `FireRoutines`.

Ce qui le distingue : **chaque prévision est archivée, puis confrontée à ce que les satellites ont observé**. Des vues SQL mesurent son erreur à chaque échéance, et un garde-fou (`dwh.fn_boucle_verification`) ne le recalibre que si un biais significatif apparaît.

| Prévisions de 2026 reconstituées a posteriori, coefficients appris sur 2024-2025 | Valeur |
|---|---|
| AUC de l'indice | **0,883** à J+1, 0,873 à J+7 (climatologie par zone et par mois : 0,858) |
| Erreur de Brier en moins que la climatologie | **14,6 %** à J+1 (IC 95 % : 9,6 à 19,4), encore **10,3 %** à J+7 |
| Jours-zone avec feu couverts en surveillant le tiers le plus dangereux | 74,5 % (climatologie : 71,1 %) |
| Jours-zone avec feu qu'un seul satellite aurait manqués | 42,8 % |

**Limites à connaître.** Toutes les années ne sont pas aussi bonnes : avec la météo prévue à l'époque, l'erreur à J+1 baisse de 7,4 % en 2025, mais elle **augmente de 11,9 % en 2024**, où l'indice surestime le danger de 10 points. Ces prévisions n'ont pas été publiées à l'avance : elles sont recalculées avec la météo prévue à l'époque. Celles émises en direct sont encore trop peu nombreuses pour conclure (90 au 01/01/2027). L'indice sous-estime légèrement, surtout dans la classe « modéré » (21 % annoncés, 25 % observés). Le simulateur de propagation n'est pas validé : comparé à 30 feux réels, il a surestimé la surface d'un facteur médian de 52, et il ne répond plus sous 20 km/h de vent.

### Machine learning : quatre algorithmes comparés

L'IDF est une **régression logistique**. Nous l'avons comparée à un Random Forest, un Gradient Boosting et un réseau de neurones, avec les mêmes informations : apprentissage sur 4 386 jours-zone de 2024-2025, réglages choisis par validation croisée entre ces deux années, puis un seul test sur 2 142 jours-zone de 2026.

| Modèle | Réglages essayés | Brier, validation 2024-2025 | AUC 2026 | Brier 2026 | Gain sur la climatologie |
|---|---|---|---|---|---|
| **Régression logistique en production (IDF)** | **1, valeur par défaut** | **0,1207** | **0,889** | **0,1199** | **15,7 %** |
| Réseau de neurones | 9 | 0,1168 | 0,890 | 0,1204 | 15,4 % |
| Régression logistique réglée | 7 | 0,1183 | 0,887 | 0,1214 | 14,7 % |
| Random Forest | 15 | 0,1189 | 0,885 | 0,1242 | 12,7 % |
| Gradient Boosting | 36 | 0,1173 | 0,884 | 0,1244 | 12,6 % |
| Climatologie | – | – | 0,859 | 0,1423 | 0 (référence) |

Aucun ne fait significativement mieux sur 2026. L'écart avec le réseau de neurones n'est pas significatif ; l'erreur du Random Forest et du Gradient Boosting est plus haute d'environ 4 %. À performance équivalente, nous gardons le modèle le plus simple, explicable et calculable dans Talend.

**À savoir.** La comparaison a été faite après le choix du modèle : elle le vérifie, elle ne l'a pas guidé. En validation sur 2024-2025, l'ordre était différent : le réseau de neurones était premier et le modèle en production dernier, avec des écarts faibles. Les variables avaient été choisies avec la régression logistique et en ayant déjà regardé 2026, ce qui peut l'avantager. Enfin, ces chiffres utilisent la météo observée ; avec la météo prévue, le gain à citer est 14,6 % à J+1. Script : `recherche/comparer_modeles.py`.

Étude reproductible : `recherche/etude_idf.py` (choix de la formule, météo observée), puis `recalculer_previsions.py` et `mesurer_previsions.py` (chiffres ci-dessus), `comparer_simulateur.py` (simulateur). Résultats dans `recherche/*.json` et `data/verification/`.
Les arguments de chaque choix du projet sont dans [`docs/ARGUMENTAIRE.md`](docs/ARGUMENTAIRE.md).

## Architecture

```
NASA FIRMS (3 satellites)      GitHub Actions, environ toutes les 6 h
Open-Meteo (obs. + J+7)   ──▶  J0_nasa_nrt, J0_meteo ──▶ Apache Kafka ──▶ J0_kafka_fichiers
                               (mode direct de secours si Kafka est injoignable)
                                        │
                                        ▼
                               J1 transit ─▶ J2 détections ─▶ J3 météo + indice ─▶ J4 contrôles + garde-fou ─▶ J5 simulation
                                        │
                                        ▼
                               Neon (PostgreSQL) : stg ─▶ dwh (constellation) ─▶ ops (lots, rejets, contrôles)
                                        │
                                        ▼
                               Power BI : accueil et 8 pages, cartes satellite, simulateur théorique, seuil d'alerte réglable
```

## Tableaux de bord Power BI

Neuf pages : accueil (carte des six zones), synthèse décisionnelle, prévision à sept jours, surveillance en temps quasi réel, simulateur de propagation, activité des feux, fiabilité de l'indice, qualité et chaîne de collecte, méthode et limites. La page des scénarios est masquée, car le modèle n'est pas validé : ses résultats ont été recalculés à l'identique, mais 14 simulations sur 17 ne montrent aucune croissance et aucune n'a été comparée à un feu réel. Le segment « seuil d'alerte » traduit le rapport coût / perte du décideur et recalcule le plan de mobilisation.

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="rapport/sources/img/powerbi/pbi_synthese.png" alt="Page Synthèse décisionnelle"><br>
      <b>Synthèse décisionnelle</b><br>La recommandation du jour et le danger par zone. <i>Journée du 29 août 2026 rejouée.</i>
    </td>
    <td width="50%" valign="top">
      <img src="rapport/sources/img/powerbi/pbi_prevision.png" alt="Page Prévision à sept jours"><br>
      <b>Prévision à sept jours</b><br>Où et quand mobiliser, selon le seuil choisi. <i>Semaine du 29 août 2026 rejouée.</i>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="rapport/sources/img/powerbi/pbi_temps_reel.png" alt="Page Surveillance en temps quasi réel"><br>
      <b>Surveillance en temps quasi réel</b><br>Les détections des trente derniers jours et l'état de la collecte.
    </td>
    <td width="50%" valign="top">
      <img src="rapport/sources/img/powerbi/pbi_activite.png" alt="Page Activité des feux"><br>
      <b>Activité des feux</b><br>Toutes les détections depuis 2024, par mois, zone et satellite.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="rapport/sources/img/powerbi/pbi_fiabilite.png" alt="Page Fiabilité de l'indice"><br>
      <b>Fiabilité de l'indice</b><br>Les prévisions confrontées aux observations, à chaque échéance.
    </td>
    <td width="50%" valign="top">
      <img src="rapport/sources/img/powerbi/pbi_simulateur.png" alt="Page Simulateur de propagation"><br>
      <b>Simulateur de propagation</b><br>Calcul théorique, non validé sur des feux réels. <i>Réglage manuel : vent de 40 km/h, humidité de 20 %.</i>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="rapport/sources/img/powerbi/pbi_qualite.png" alt="Page Qualité des données"><br>
      <b>Qualité des données</b><br>Fraîcheur, continuité, rejets et contrôles croisés.
    </td>
    <td width="50%" valign="top">
      <img src="rapport/sources/img/powerbi/pbi_methode.png" alt="Page Méthode et limites"><br>
      <b>Méthode et limites</b><br>D'où viennent les chiffres et ce que l'outil ne sait pas faire.
    </td>
  </tr>
</table>

Captures du 2 janvier 2027 (simulateur : 1er janvier 2027).

Ouverture, actualisation et publication : [`docs/PUBLIER_POWER_BI.md`](docs/PUBLIER_POWER_BI.md).

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `talend/` | sources des jobs Talend (J0 à J5, J_PIPELINE, J_TEMPS_REEL), routines `FireRoutines` et `FireFlux`, code des tJava, captures |
| `etl/` | job `J_TEMPS_REEL` exporté (exécutable Java autonome) et `construire.py`, qui le reconstruit sans Talend Studio |
| `data/` | fichiers sources mis à jour par la chaîne, `data/verification/` pour l'étude de l'indice |
| `sql/` | scripts de création des schémas, vues, contrôles et de la boucle de vérification |
| `base/` | sauvegarde initiale de l'entrepôt |
| `powerbi/` | projet Power BI au format PBIP (9 pages, modèle TMDL) et son générateur Python |
| `deploy/` | `docker-compose.yml` (Kafka et sa console), lancement local de la chaîne vers Neon |
| `recherche/` | étude de l'indice : comparaison aux références, échéances, garde-fou, valeur pour la décision |
| `simulation/` | inférence du modèle de propagation et explications SHAP |
| `rapport/` | rapport LaTeX et PDF |
| `docs/` | argumentaire, guide de publication Power BI, correctifs |
| `dashboard/` | ancien prototype Streamlit, remplacé par Power BI |

## Mise en service

### En ligne (GitHub Actions + Neon)

1. Secrets du dépôt (*Settings > Secrets and variables > Actions*) : `NEON_URL` et `NASA_FIRMS_KEY`.
2. Appliquer les scripts `sql/` à la base Neon (ils sont rejouables).
3. *Actions > Chaîne temps réel (Talend) > Run workflow* : ensuite automatique (proposé toutes les heures, GitHub en exécute environ un toutes les 6 h). Kafka est démarré comme service du flux de travail.

### En local

1. Placer la clé NASA dans `secrets/cle_nasa.txt` et l'adresse Neon dans `secrets/neon_url.txt` (dossier ignoré par git).
2. Kafka et sa console : `docker compose -f deploy/docker-compose.yml up -d`, console sur `http://localhost:8085`.
3. Un passage de la chaîne vers Neon : `bash deploy/lancer_neon.sh`.
4. Après une modification d'une routine ou d'un tJava : `python etl/construire.py`.
5. Power BI : ouvrir `powerbi/FireWatchBI.pbip`, cliquer *Actualiser*.

## Auteures

Syrine Maaref et Dorra Trabelsi, cycle ingénieur, spécialité Business Intelligence, IT Business School (ITBS), Nabeul.
Encadrante : Dr Kaouther Ben Ali.
