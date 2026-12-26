# Rapport Power BI FireWatch BI

Projet `FireWatchBI.pbip` : 8 pages, 29 tables, 137 mesures DAX, source = entrepôt Neon (vues `dwh.v_*`).

Pages : synthèse décisionnelle, prévision à sept jours, surveillance en temps quasi réel, simulateur de propagation, activité des feux,
fiabilité de l'indice, scénarios de propagation, qualité et chaîne de collecte.

Le projet est entièrement généré par `_generateur/generer_pbip.py`. Pour le modifier, changer le générateur puis lancer
`python powerbi/_generateur/generer_pbip.py`. Ne pas modifier les fichiers générés et ne pas enregistrer depuis Power BI Desktop.

Les fonds de carte satellite (`_generateur/fonds/`) sont produits une fois par `_generateur/carte_satellite.py`
(mosaïque Sentinel-2 cloudless d'EOX IT Services GmbH, CC BY 4.0, données Copernicus Sentinel modifiées 2016 et 2017).
Les coordonnées des localités viennent de GeoNames (CC BY 4.0).

Ouverture, actualisation et publication : voir `docs/PUBLIER_POWER_BI.md`.
