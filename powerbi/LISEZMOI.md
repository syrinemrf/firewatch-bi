# Tableaux de bord Power BI : FireWatch BI

Projet Power BI au format PBIP : modèle sémantique en TMDL, rapport en PBIR. Ces fichiers texte se versionnent dans Git.
Le modèle importe les vues `dwh` et `ops` de la base **Neon**, que GitHub Actions met à jour toutes les 3 heures.

| Dossier / fichier | Rôle |
|---|---|
| `FireWatchBI.pbip` | Fichier à ouvrir dans Power BI Desktop |
| `FireWatchBI.SemanticModel/` | 14 tables, 6 relations, 64 mesures DAX (table « Mesures ») |
| `FireWatchBI.Report/` | 5 pages, thème FireWatch |
| `_generateur/generer_pbip.py` | Script qui régénère tout le projet (`python generer_pbip.py`) |

## Ouvrir et actualiser

1. Installer **Power BI Desktop** depuis le Microsoft Store.
2. Ouvrir `FireWatchBI.pbip`. Si Desktop refuse le format, activer dans *Fichier > Options > Fonctionnalités en préversion* :
   « Enregistrement du projet Power BI (.pbip) », « Format TMDL » et « Format de rapport PBIR ». Redémarrer Desktop ensuite.
3. Cliquer sur *Accueil > Actualiser*. À la demande d'identifiants **PostgreSQL**, choisir *Base de données* et saisir
   l'utilisateur et le mot de passe de la chaîne de connexion Neon (console Neon > *Connect*). Laisser le chiffrement activé.
   Power BI les garde dans son coffre local : ils ne sont écrits dans aucun fichier du projet.
4. Pour le rendu, utiliser *Fichier > Enregistrer sous > .pbix*. Le .pbix contient les données importées et s'ouvre sans connexion.

Le serveur et la base sont des paramètres (*Transformer les données > Paramètres*) : `Serveur`, `Base`.

## Pages

| Page | Question à laquelle elle répond |
|---|---|
| Synthèse décisionnelle | Que faut-il faire aujourd'hui ? Recommandation, zones en danger élevé, foyers des dernières 24 h, comparaison avec l'an dernier |
| Prévision du danger | Où et quand le danger sera-t-il élevé dans les prochains jours ? L'indice est-il fiable ? |
| Activité des feux | Combien de feux, quand et où ? (filtres année et zone) |
| Scénarios de propagation | Jusqu'où un départ de feu peut-il s'étendre selon la météo, et pourquoi ? |
| Qualité des données | Peut-on faire confiance aux chiffres ? (fraîcheur, rejets, contrôles croisés) |

Un bandeau coloré en haut des pages indique l'état des données : vert si elles sont à jour (6 h au plus et prévision qui couvre
aujourd'hui), orange si elles sont en retard (48 h au plus), rouge si elles sont périmées. Si les données sont en retard, le
danger affiché est celui du dernier jour disponible et la recommandation le précise.

## Règles reprises du tableau de bord Streamlit

- Classes de l'indice de danger feu (IDF) : très faible < 5 %, faible ≥ 5 %, modéré ≥ 15 %, élevé ≥ 30 %, très élevé ≥ 50 %.
- Heures affichées en heure de Tunis (UTC+1).
- « Feux depuis le 1er janvier » est comparé à la **même période** de l'année précédente, et non à l'année entière.
