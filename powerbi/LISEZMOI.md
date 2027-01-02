# Rapport Power BI FireWatch BI

Projet `FireWatchBI.pbip` : 9 pages visibles et une masquée, 30 tables, 208 mesures DAX, source = entrepôt Neon (vues `dwh.v_*`).

Pages : accueil (carte des six zones, chiffres clés, accès aux pages), synthèse décisionnelle, prévision à sept jours, surveillance en temps quasi réel, simulateur de propagation, activité des feux,
fiabilité de l'indice, qualité et chaîne de collecte, méthode et limites. La page des scénarios de propagation est masquée (poids du modèle non disponibles pour la vérifier).

Le projet est entièrement généré par `_generateur/generer_pbip.py`. Pour le modifier, changer le générateur puis lancer
`python powerbi/_generateur/generer_pbip.py`. Ne pas modifier les fichiers générés et ne pas enregistrer depuis Power BI Desktop.

Navigation : une barre de boutons dans l'en-tête de chaque page et les tuiles de l'accueil. Dans Power BI Desktop,
un bouton se suit avec Ctrl + clic ; dans le rapport publié, un simple clic suffit.

Les fonds de carte satellite (`_generateur/fonds/`) sont produits une fois par `_generateur/carte_satellite.py`
(mosaïque Sentinel-2 cloudless d'EOX IT Services GmbH, CC BY 4.0, données Copernicus Sentinel modifiées 2016 et 2017).
Les coordonnées des localités viennent de GeoNames (CC BY 4.0).

Ouverture, actualisation et publication : voir `docs/PUBLIER_POWER_BI.md`.
