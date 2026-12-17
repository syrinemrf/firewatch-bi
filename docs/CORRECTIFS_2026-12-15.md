# FireWatch BI : audit et correctifs du 15/12/2026

## 1. Ce qui a été corrigé sur le poste

| Élément | Problème constaté | Correctif |
|---|---|---|
| J2, J3, J5 (tMap_1) | La condition `Var.cause == null` a été saisie dans le **champ de recherche de colonnes** (`columnNameFilter`) au lieu du **filtre d'expression**. Le filtre n'a donc jamais été compilé : toute ligne invalide part vers « valide » et la sortie « rejet » n'est jamais alimentée (d'où « 0 ligne rejetée » sur la page Qualité). | Filtre appliqué dans le code Java exporté, puis jars recompilés : valide si `Var.cause == null`, sinon rejet tracé dans `ops.rejet`. |
| J3 (tMap_1) | `Var.dk` typé `int` (non nullable) : la première ligne météo invalide provoque une `NullPointerException` qui arrête toute la chaîne. Déclenché le 15/12 par une prévision Open-Meteo à −0,1 mm de pluie (N3 et N6, 16/12). | `Var.dk` passé en `Integer`. Les 2 lignes sont maintenant rejetées et tracées, et la chaîne va au bout. |
| J0_nasa_nrt | Le CSV temps réel est écrit **sans colonne `type`**, alors que J1 lit les colonnes par position : la valeur « NRT » tombait dans `type`. Avant le correctif, J2 aurait planté (`Integer.valueOf("NRT")`) au premier feu détecté en temps réel. | J0 écrit une colonne `type` vide (→ type 9 dans J2, comme prévu). Fichier `data/nord/nasa_comblement_temps_reel.csv` migré. |
| `J_TEMPS_REEL_run.bat` | Fins de ligne Unix (LF). | Converti en CRLF. |
| `lancer_temps_reel.bat` | Appel du lanceur par chemin relatif. | Appel par chemin complet (plus robuste en tâche planifiée). |
| Données | Dernière exécution le 04/12. | Chaîne relancée le 15/12 : météo jusqu'au 17/12, contrôles croisés 3/3 conformes. Novembre vérifié auprès de la NASA : aucun feu après le 02/11, il n'y a pas de trou de données. |
| Tableau de bord | Des données périmées étaient présentées comme actuelles : titre « Synthèse du 06/12 » le 15/12 et « surveillance normale » sans aucune donnée récente. | Nouveau module `lib/etat.py` : bandeau rouge ou orange et décision neutralisée quand les données ont plus de 48 h ou ne couvrent pas aujourd'hui. Voir le détail ci-dessous. |

Sauvegardes : `_hors_projet/correctif_tmap_2026-12-15/` (jars et sources Java d'origine), `_hors_projet/dashboard_avant_2026-12-15/`,
`_hors_projet/sauvegarde_base_2026-12-15.sql` (dump de la base avant relance).

### Tableau de bord : détail des changements
- **Toutes les pages de décision** (Synthèse, Prévision, Temps réel) : bandeau d'état des données ; la barre latérale affiche un état coloré (à jour, en retard ou périmé) et la date du dernier feu.
- **Synthèse** : la décision intègre les feux des dernières 24 h et le nombre de jours sans feu. Les 6 zones sont toujours affichées, avec la mention « prévision indisponible » si une ligne a été rejetée. Le bilan annuel est comparé à la **même période** et arrêté à la dernière donnée (l'ancien calcul coupait les 29, 30 et 31 du mois et mélangeait jours prévus et jours observés). Une note signale que l'année en cours mélange archive consolidée et flux temps réel. La page ne plante plus le 1er janvier (année sans détection).
- **Prévision** : les taux de base (2024-2025 contre 2026) sont calculés depuis l'entrepôt au lieu d'être écrits en dur.
- **Temps réel** : la tuile « Dernière collecte » remplace « Fraîcheur ». Si la chaîne est arrêtée, la page dit « surveillance impossible » au lieu de « surveillance normale ».
- **Activité** : pour l'année en cours, la comparaison se fait à date (l'ancien calcul opposait une année partielle à une année complète).
- **Qualité** : libellés des rejets, avec une explication des doublons.
- `requirements.txt` : `streamlit>=1.52`. Avant cette version, les sections `[theme.light]`/`[theme.dark]` de `config.toml` sont ignorées et la charte n'est pas appliquée. `use_container_width` est remplacé par `width="stretch"`.

## 2. À refaire dans Talend Studio (sinon le prochain export écrase les correctifs)

1. **J2_f_detection, J3_f_meteo_jour, J5_simulation**, dans le tMap_1 :
   - sortie `valide` : cliquer sur le bouton **« Activer le filtre d'expression »** (icône entonnoir avec +), saisir `Var.cause == null`, puis **vider le champ de recherche de colonnes** ;
   - sortie `rejet` : laisser « Catch output reject » à *true* et vider le champ de recherche de colonnes.
2. **J3_f_meteo_jour**, dans le tMap_1, table `Var` : variable `dk`, cocher **Nullable** (type `Integer`).
3. **J0_nasa_nrt**, dans le tJava_1 : remplacer `l + ",flux_nasa"` par `l + ",type,flux_nasa"`, et `l + ",NRT"` par `l + ",,NRT"`.
4. Réexporter J_TEMPS_REEL, puis copier les jars dans `deploy/J_TEMPS_REEL/` et dans le dépôt GitHub (`etl/J_TEMPS_REEL/`).
5. Facultatif : dans J0_meteo, ramener à 0 les pluies prévues légèrement négatives (artefact du modèle ECMWF), pour ne pas perdre une zone-jour de prévision.

## 3. Restant à faire (décisions du propriétaire)

- ~~**Tâche planifiée locale absente**~~ ✅ Fait le 17/12 : `deploy/installer_planification.bat` installée, tâche Windows active (toutes les 30 min).
- ~~**GitHub Actions**~~ ✅ Fait le 17/12 : `.gitignore` corrigé (commit `ffdb61b`), la chaîne temps réel fonctionne à nouveau. Vérifier que le secret `NEON_URL` est bien présent dans le dépôt.
- ~~**Publication Neon depuis le poste**~~ ✅ Fait le 17/12 : `secrets/neon_url.txt` créé localement, `publier_neon.bat` fonctionnel.
- ~~**Corrections Talend**~~ ✅ Fait le 17/12 (commit `2ee3ba9`) : tMap corrigés dans J2, J3, J5, J0 (XML modifié directement). L'export `etl/J_TEMPS_REEL/` embarque les mêmes corrections.
- ~~**Power BI**~~ ✅ Fait le 17/12 (commits `573a37c`, `bed3edf`, `c137d8c`) : projet PBIP généré avec 5 pages, 14 tables, 64 mesures DAX, 65 visuels et thème FireWatch.
- **Rapport** : le chapitre 4 annonce une exécution automatique toutes les 3 h et un « rattrapage automatique des exécutions manquées ». En réalité, la chaîne en ligne n'a jamais réussi et J0 ne remonte que 14 jours. Pour un arrêt plus long, utiliser `deploy/rattrapage_nasa_nrt.py AAAA-MM-JJ AAAA-MM-JJ`.
- **Sécurité** : les jars Talend embarquent `log4j-core 2.13.2`, vulnérable à Log4Shell (CVE-2021-44228). Le risque est faible ici (aucune entrée utilisateur journalisée), mais à signaler en soutenance ou à mettre à jour (2.17.1 ou plus).
