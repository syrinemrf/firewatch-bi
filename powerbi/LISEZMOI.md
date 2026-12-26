# Rapport Power BI FireWatch BI

Projet `FireWatchBI.pbip` : 7 pages, 19 tables, 97 mesures DAX, source = entrepôt Neon (vues `dwh.v_*`).

Pages : synthèse décisionnelle, prévision à sept jours, surveillance en temps quasi réel, activité des feux,
fiabilité de l'indice, scénarios de propagation, qualité et chaîne de collecte.

Le projet est entièrement généré par `_generateur/generer_pbip.py`. Pour le modifier, changer le générateur puis lancer
`python powerbi/_generateur/generer_pbip.py`. Ne pas modifier les fichiers générés et ne pas enregistrer depuis Power BI Desktop.

Ouverture, actualisation et publication : voir `docs/PUBLIER_POWER_BI.md`.
