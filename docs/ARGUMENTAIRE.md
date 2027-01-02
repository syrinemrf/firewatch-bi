# Argumentaire du projet FireWatch BI

Ce document donne, pour chaque choix du projet, l'argument à avancer devant le jury. Il se termine par la façon de présenter l'innovation et par les questions probables avec leur réponse. Tous les chiffres viennent de l'entrepôt ou de `recherche/resultats_etude.json` (état au 26/12/2026).

## 1. L'idée en une minute

> Les plateformes existantes (EFFIS, GWIS, FIRMS) montrent des feux et des indices météo, mais aucune ne dit au décideur tunisien si l'indice affiché hier s'est révélé juste. FireWatch BI construit avec Talend un entrepôt qui réunit feux, météo et simulations, et y ajoute un indice de danger **qui se vérifie lui-même** : il annonce une probabilité de feu par zone jusqu'à 7 jours à l'avance, archive chaque prévision, la confronte à ce que les satellites ont vu, et se recalibre seulement si un biais est prouvé. Le décideur lit dans Power BI où surveiller, quand mobiliser, et quelle confiance accorder à l'indice.

Trois chiffres à retenir :
- **0,883** : AUC à J+1 des prévisions de 2026, reconstituées a posteriori, avec des coefficients appris sur 2024-2025.
- **14,6 %** d'erreur en moins que la climatologie par zone et par mois à J+1 (encore **10,3 %** à 7 jours).
- **42,8 %** des jours-zone avec feu auraient été manqués avec un seul satellite (un jour-zone = un jour compté dans une zone).

## 2. Choix méthodologiques

| Choix | Pourquoi | Pourquoi pas l'alternative |
|---|---|---|
| **Kanban** (tableau à 4 colonnes, au plus 2 tâches en cours par personne, 5 phases jalonnées) | L'équipe est un binôme : les rôles et cérémonies de Scrum auraient pesé plus que le travail. Le besoin a évolué en cours de route (un satellite puis trois, Streamlit puis Power BI, l'indice reconstruit) : un flux continu absorbe le changement tout de suite. Les tâches sont de tailles très inégales. La limite d'en-cours oblige à finir avant de commencer autre chose. Un point d'avancement avec l'encadrante clôt chaque phase. | Cascade : suppose un besoin figé dès le départ. Scrum (proposé par le plan) : trois rôles et des sprints à capacité fixe, trop lourd pour deux personnes ; à dire tel quel si la question est posée. |
| **GIMSI** pour la partie décisionnelle | La méthode part des objectifs du décideur et descend vers les indicateurs, puis vers le système. C'est ce qui a donné la page de synthèse : une recommandation, pas un catalogue de graphiques. | Kimball seul : centré sur l'entrepôt, pas sur le choix des indicateurs. Balanced Scorecard : pensé pour la stratégie d'entreprise, quatre axes qui ne correspondent pas à un observatoire. |
| **CRISP-DM** pour l'indice | Cycle court en six étapes avec retour explicite de l'évaluation vers la compréhension du métier. Ce retour a servi : la première version de l'indice a échoué à l'évaluation et a été reconstruite. | CRISP-ML(Q) : ajoute l'assurance qualité et la surveillance d'un modèle lourd en production, démesuré pour une régression logistique ; nous en reprenons une idée, la surveillance, avec le garde-fou. SEMMA et KDD : pas d'étape métier ni de déploiement. |

## 3. Choix techniques

| Choix | Argument |
|---|---|
| **Talend Open Studio 8** | Outil imposé par le module, gratuit, visuel, et chaque job est un programme Java exportable : c'est ce qui permet de l'exécuter sur GitHub Actions sans serveur Talend. |
| **Tout le calcul dans Talend** (tMap, routines Java) | Les mesures sont stockées dans les tables de faits, pas recalculées par le tableau de bord. Un seul endroit de vérité, et l'indice est disponible pour n'importe quel outil de restitution. |
| **Contrôles croisés Java / SQL** (job J4) | Chaque règle métier écrite en Java est recalculée en SQL et l'écart est journalisé. Résultat : 0 écart sur 17 024 lignes. C'est la preuve que l'ETL fait ce qu'il dit. |
| **PostgreSQL, hébergé sur Neon** | Libre, SQL complet (fonctions de fenêtre pour l'AUC, fonctions PL/pgSQL pour le garde-fou), connecteur natif dans Talend et Power BI. Neon : offre gratuite, mise en veille automatique, aucune administration. |
| **Schéma en constellation** | Plusieurs faits de grains différents (détection, jour-zone, pas de simulation, prévision émise) partagent les mêmes dimensions (date, zone). Une étoile unique aurait forcé un grain commun et perdu de l'information. |
| **Trois schémas stg / dwh / ops** | Sépare le brut, le modèle dimensionnel et la traçabilité (lots, rejets, contrôles). On peut tout recharger depuis stg et tout auditer dans ops. |
| **Architecture ascendante (Bottom-Up, Kimball)** | Chaque fait est un data mart livré dans une phase ; l'entrepôt est l'union de ces marts reliés par des dimensions conformes. Adapté à une livraison par incréments. |
| **Table de faits bitemporelle `f_prevision_idf`** | Le grain porte le jour visé et le jour d'émission. Sans cela on ne pourrait pas juger une prévision à J+3 : on ne garderait que la dernière valeur. |
| **Power BI** à la place de Streamlit | Outil de restitution de référence en entreprise, modèle sémantique et mesures DAX, filtres croisés, publication et actualisation planifiée sans serveur à maintenir. Streamlit était un prototype : il demandait du code pour chaque interaction et un hébergement à surveiller. |
| **Rapport Power BI généré par script** (`powerbi/_generateur/generer_pbip.py`, format PBIP) | Le rapport est du texte versionné : reproductible, comparable d'une version à l'autre, et reconstruit en une commande si le modèle change. |
| **Apache Kafka** | Découple la collecte du chargement, conserve les messages, permet d'ajouter un consommateur (alerte) sans toucher aux jobs. Voir section 5 pour l'intégration à Talend. |
| **GitHub Actions, environ toutes les 6 h** | Gratuit pour un dépôt public, planification intégrée, secrets chiffrés, journal de chaque passage. Aucun poste ne doit rester allumé. |
| **Docker** | Kafka en local (`deploy/docker-compose.yml`) et comme service du flux de travail ; base de test identique à la production. Même environnement partout. |
| **Données ouvertes NASA FIRMS et Open-Meteo** | Gratuites, mondiales, mises à jour plusieurs fois par jour, documentées. VIIRS 375 m détecte des feux plus petits que MODIS 1 km. ERA5 pour le passé, ECMWF IFS pour le récent et la prévision : la meilleure prévision globale disponible gratuitement. |
| **Six zones** | Compromis entre finesse et nombre d'observations : assez de jours avec feu par zone pour apprendre une saison propre à chacune. |

## 4. Choix des tableaux de bord

| Page | Question du décideur | Argument de conception |
|---|---|---|
| Accueil | Où est le danger ? | Très peu de texte : on comprend en quelques secondes. Les six zones sont à leur vraie position sur l'image satellite, avec leur probabilité et leur couleur ; un grand chiffre donne le risque maximal, une pastille dit s'il faut agir. Quatre chiffres clés, puis huit tuiles avec icône. Les explications sont sur les pages suivantes. La page suit le jour de référence et le seuil choisis ailleurs : elle ne peut pas contredire la synthèse. |
| Synthèse décisionnelle | Que dois-je faire aujourd'hui ? | La page commence par une phrase de recommandation, verte ou rouge, avant tout graphique. Le bandeau d'état dit si les données sont à jour : une décision sur des données périmées est dangereuse. |
| Prévision à sept jours | Où et quand mobiliser cette semaine ? | Le segment « seuil d'alerte » traduit le rapport coût/perte du décideur. Le plan « Mobiliser / Pas d'alerte » se recalcule aussitôt. Deux décideurs aux moyens différents n'ont pas le même plan : l'outil le respecte. |
| Surveillance en temps quasi réel | Que se passe-t-il maintenant ? | Détections de feu des 30 derniers jours, par satellite, avec l'heure de Tunis et l'état de chaque satellite. |
| Simulateur de propagation | Si un feu se déclenche ici, où peut-il aller ? | On choisit un lieu de départ (40 localités ou les 8 dernières détections). Le calcul prend la météo du jour de la zone, ou un réglage manuel du vent, de l'humidité et de la température. La carte satellite montre les contours à 1, 2, 3, 6 et 12 h, et un tableau donne les localités atteintes en moins de 24 h. |
| Activité des feux | Quelle est la saison, quelles zones ? | Vue historique filtrable par année, zone et satellite, avec chaque détection placée sur l'image satellite. |
| Fiabilité de l'indice | Puis-je faire confiance à l'indice ? | C'est la page de l'innovation : erreur selon l'échéance face à la climatologie, probabilité annoncée face à fréquence observée, verdict du garde-fou. |
| Scénarios de propagation | Si un feu part, jusqu'où ira-t-il ? | Cinq scénarios météo sur des départs réels, avec l'effet de chaque variable (SHAP). |
| Qualité et chaîne de collecte | Les données sont-elles fiables ? | Passages par jour, lots, rejets, contrôles croisés. Transparence complète sur la chaîne. |

Cinq choix communs à plusieurs pages :

- **Code couleur selon la situation.** Vert : normal. Ambre : à surveiller. Rouge : agir. Gris : la donnée est trop ancienne pour conclure. Un mot ou un chiffre accompagne toujours la couleur, car environ 8 % des hommes distinguent mal le rouge et le vert. Les chiffres purement descriptifs (total depuis 2024, vitesse simulée) restent neutres : si tout est coloré, plus rien n'attire l'œil. Règles : pour les détections, vert jusqu'à la médiane des jours depuis 2024, ambre jusqu'au 9e décile, rouge au-delà ; pour les zones, rouge dès que le seuil d'alerte est atteint ; pour les satellites, vert à partir de deux en service ; pour l'indice, vert s'il bat la climatologie. Les repères des détections se recalculent à chaque actualisation.
- **Le mot « détection de feu », pas « feu » ni « foyer ».** Une détection est un point chaud vu par satellite sur un carré d'environ 375 m. Un même incendie en produit plusieurs, et il est revu à chaque passage : dire « 6 830 feux » serait faux. De même, quand aucune zone n'atteint le seuil, le tableau de bord affiche « Pas d'alerte », et non « Normal » ou « Aucun risque » : une probabilité sous le seuil n'est pas un danger nul.

- **Navigation dans Power BI.** Une barre de boutons dans l'en-tête de chaque page (la page courante est mise en évidence) et les tuiles de l'accueil. Nous n'avons pas construit de site ou d'application autour du rapport : ce serait un outil de plus à héberger, et les segments du seuil et du jour de référence ne seraient plus synchronisés entre les pages. Dans Power BI Desktop, un bouton se suit avec Ctrl + clic ; une fois publié, un simple clic suffit.
- **Cartes sur image satellite.** Les cartes sont des nuages de points posés sur la mosaïque Sentinel-2 cloudless (EOX, licence CC BY 4.0), calée sur les axes de longitude et de latitude. L'image est dans le projet : la carte s'affiche sans service de cartographie externe, donc aussi avec « Publier sur le web ». Les visuels de carte de Power BI (Azure Maps, ArcGIS) dépendent des réglages du compte et ne sont pas tous acceptés par la publication sur le web.
- **Jour de référence.** Un calendrier, synchronisé entre les pages de décision, permet de rejouer un jour passé. Vide, il montre le jour courant. Utile pour le retour d'expérience et pour la démonstration hors saison. Un bandeau gris prévient que les valeurs sont celles enregistrées pour chaque jour, et non la prévision émise ce jour-là.
- **Simulateur calculé en DAX.** Aucune table de faits : les contours sont recalculés à chaque sélection. Vitesse du front = 10 % du vent à 10 m par temps sec (Cruz et Alexander, 2019), freinée par l'humidité du combustible (Gould et al., 2007) ; forme = ellipse dont l'allongement croît avec le vent (méthode canadienne FBP, 1992).

Couleurs : une teinte brique pour le danger et les valeurs clés, un bleu sarcelle pour la référence, un vert pour ce qui est conforme. Pas de rouge vif : l'outil informe, il n'alarme pas.

## 5. L'innovation et comment la présenter

### Ce qui est nouveau
1. **Un indice qui se vérifie lui-même, à plusieurs échéances.** Calcul dans le tMap de J3 ; archivage de chaque prévision (zone, jour visé, jour d'émission) ; vérification par des vues SQL (Brier, AUC, biais, par échéance) ; garde-fou qui ne corrige que si le biais sur 180 jours est significatif (écart réduit d'au moins 3).
2. **Une collecte multi-satellite avec reprise** : trois satellites VIIRS, la chaîne continue si l'un s'arrête.
3. **Kafka dans Talend Open Studio** sans composant payant, par le client Java officiel, avec un mode direct de secours.
4. **Un déploiement gratuit et autonome**, et un exécutable Talend reconstruit sans le Studio (`etl/construire.py`).

Le modèle U-Net de propagation vient d'un projet antérieur : le présenter comme réutilisé, pas comme une nouveauté.

### Le récit à tenir (3 minutes)
1. **Le problème.** « Tous les systèmes affichent un indice de danger. Aucun ne montre s'il avait raison. »
2. **Notre première version nous a trompées.** « Elle avait une AUC de 0,85, cela semblait bon. Nous l'avons comparée à une référence triviale, la fréquence habituelle par zone et par mois : 0,86. Notre indice ne servait à rien de plus qu'un calendrier. » Cette honnêteté est un point fort : elle montre une démarche scientifique.
3. **Ce que nous avons changé.** Saison propre à chaque zone, météo, feux récents vus par satellite. Trois sources déjà dans l'entrepôt. Montrer le tableau d'apport de chaque source (rapport, chapitre 4).
4. **La preuve.** À J+1, AUC 0,883 et 14,6 % d'erreur en moins que la climatologie, intervalle de confiance qui exclut zéro ; encore 10,3 % à 7 jours, avec les prévisions météo réellement émises à l'époque. Dire soi-même que ces prévisions sont reconstituées et que le direct (90 prévisions) est trop court pour conclure.
5. **Le garde-fou.** Montrer la figure du biais : l'ancien indice dérive jusqu'à −28 points, le garde-fou le corrige 351 jours sur 351 ; le nouvel indice n'est jamais touché.
6. **La décision.** Ouvrir Power BI, page « Prévision à sept jours », passer le seuil de 30 % à 10 % : le plan de mobilisation change sous les yeux du jury. Puis page « Fiabilité de l'indice ».

### Démonstration conseillée
1. Page GitHub Actions : la liste des passages horaires au vert.
2. Console Kafka (`http://localhost:8085` après `docker compose -f deploy/docker-compose.yml up -d`) : les deux sujets et leurs messages.
3. Power BI : partir de l'accueil (la carte et le grand chiffre), puis synthèse, puis prévision avec le seuil, puis fiabilité. Pour montrer une journée de feux, choisir le 29/08/2026 dans « Jour de référence » : cinq zones à mobiliser, 118 détections de feu en 24 h (carte rouge, « Très élevé »). Ouvrir ensuite le simulateur : départ à Aïn Draham, le feu part vers le nord et atteint Tabarka en 16 h 34. Passer en « Réglage manuel » et changer la direction du vent pour montrer que la carte réagit.
4. Si le jury le demande : `dwh.f_prevision_idf` et `dwh.v_fiabilite_echeance` dans pgAdmin.

## 6. Questions probables et réponses

**Pourquoi une régression logistique et pas un modèle plus puissant ?**
Elle donne une probabilité, chaque coefficient s'explique, et elle s'écrit en quelques lignes de Java dans un tMap : Talend la calcule lui-même. Et nous avons vérifié que nous n'y perdons rien, en la comparant à trois autres algorithmes avec les mêmes informations (question suivante).

**Avez-vous comparé plusieurs modèles de machine learning ?**
Oui, quatre algorithmes : régression logistique, Random Forest, Gradient Boosting et réseau de neurones. Apprentissage sur 2024-2025 (4 386 jours-zone), réglages choisis par validation croisée entre ces deux années, un seul test sur 2026 (2 142 jours-zone, dont 634 avec feu).

| Modèle | Réglages essayés | Brier, validation 2024-2025 | AUC 2026 | Brier 2026 | Gain sur la climatologie |
|---|---|---|---|---|---|
| **Régression logistique en production (IDF)** | **1, valeur par défaut** | **0,1207** | **0,889** | **0,1199** | **15,7 %** |
| Réseau de neurones | 9 | 0,1168 | 0,890 | 0,1204 | 15,4 % |
| Régression logistique réglée | 7 | 0,1183 | 0,887 | 0,1214 | 14,7 % |
| Random Forest | 15 | 0,1189 | 0,885 | 0,1242 | 12,7 % |
| Gradient Boosting | 36 | 0,1173 | 0,884 | 0,1244 | 12,6 % |
| Climatologie | – | – | 0,859 | 0,1423 | 0 (référence) |

Aucun ne fait significativement mieux que notre modèle sur 2026. Le réseau de neurones est à égalité : son erreur est plus haute de 0,5 %, avec un intervalle de −0,6 à 1,6 % qui contient zéro. Celle du Random Forest est plus haute de 3,6 % (1,3 à 6,2 %) et celle du Gradient Boosting de 3,8 % (1,5 à 6,2 %). À performance équivalente, nous gardons le plus simple et le plus explicable.
À dire nous-mêmes : la comparaison a été faite après le choix du modèle : elle le vérifie, elle ne l'a pas guidé. En validation sur 2024-2025, l'ordre était différent : le réseau de neurones était premier et le modèle en production dernier, avec des écarts faibles. Les variables avaient été choisies avec la régression logistique et en ayant déjà regardé 2026, ce qui peut l'avantager. Enfin, ces chiffres utilisent la météo observée. Ne pas dire que la régression logistique est le meilleur modèle pour prédire les feux : c'est le meilleur choix pour ce projet.

**Pourquoi le vent n'est-il pas dans l'indice ?**
Il a été testé : aucun gain en validation croisée sur trois années. Dans le nord tunisien les feux détectés sont surtout agricoles ou humains, allumés par temps calme. Le vent ne crée pas le feu, il l'étend : il domine la simulation de propagation.

**Qu'est-ce que la climatologie et pourquoi est-ce la bonne référence ?**
La fréquence de feu observée en 2024-2025 pour la même zone et le même mois. C'est ce qu'un décideur expérimenté sait déjà. Un indice qui ne fait pas mieux n'apporte rien : c'est la référence standard en vérification des prévisions.

**Qu'est-ce que le score de Brier ?**
La moyenne du carré de l'écart entre la probabilité annoncée et ce qui s'est passé (0 ou 1). Plus il est bas, mieux c'est. Contrairement à l'AUC, il sanctionne une probabilité mal dosée.

**Votre historique de prévisions est « reconstitué » : est-ce honnête ?**
Oui. Open-Meteo conserve les prévisions ECMWF telles qu'elles ont été émises depuis mars 2024. Nous avons recalculé l'indice avec ces prévisions d'époque, jamais avec la météo observée après coup. Ces lignes sont marquées RECONSTITUEE dans la table ; les prévisions émises par la chaîne sont marquées OPERATIONNELLE.

**L'indice n'utilise-t-il pas le futur ?**
Plus maintenant, et nous l'avons corrigé nous-mêmes. Le premier calcul triait les détections avec un type que la NASA ne publie que dans ses archives, environ cinq mois plus tard. Les 49 110 prévisions ont été recalculées avec le seul tri possible en direct : le gain à J+1 passe de 14,7 % à 14,6 %. Limite restante : à J+1, la météo du soir peut venir d'un calcul publié juste après minuit. Les coefficients sont appris sur 2024-2025 ; 2026 avait été regardée lors du choix des variables, mais ce choix refait sur 2024-2025 est le même.

**Le gain de 14,6 % est-il significatif ?**
Oui : intervalle à 95 % de 9,6 % à 19,4 % à J+1, et de 5,5 % à 14,7 % à J+7, obtenu en rééchantillonnant des journées entières (les six zones d'un même jour ne sont pas indépendantes).

**L'indice bat-il la climatologie tous les ans ?**
Non. Avec la météo prévue à l'époque, l'erreur à J+1 baisse de 14,6 % en 2026 et de 7,4 % en 2025, mais elle augmente de 11,9 % en 2024 (mars à décembre), où l'indice surestime le danger de 10 points. C'est d'autant plus à dire que 2024 et 2025 ont servi à l'apprentissage. Une partie s'explique : l'historique commence en 2024, donc les sources industrielles fixes n'étaient pas encore reconnues et comptaient comme des feux récents. Avec le tri fait après coup, la perte en 2024 est encore d'environ 4 % : cela n'explique pas tout, et le reste n'est pas expliqué. Le gain de 11,8 % cité pour 2024 dans la validation croisée utilise la météo observée, pas la météo prévue.

**Pourquoi le garde-fou ne corrige-t-il qu'un paramètre ?**
Nous avons essayé d'en corriger deux (niveau et pente) : sur un indice déjà correct, cela dégradait l'AUC de 0,84 à 0,79. Corriger le niveau seulement, et seulement si le biais est significatif, répare un indice qui dérive sans abîmer un indice juste.

**Kafka est-il vraiment utile pour quelques passages par jour ?**
Pour le volume actuel, non, et nous le disons. Il apporte le découplage (ajouter une alerte sans modifier les jobs), la conservation des messages et la possibilité de passer à une collecte à chaque survol. Et si Kafka tombe, la chaîne continue en mode direct.

**Comment Kafka est-il relié à Talend sans composant Kafka ?**
Un job Talend est du Java. La routine `FireFlux` utilise la bibliothèque officielle `kafka-clients` ; les tJava de `J0_nasa_nrt` et `J0_meteo` publient, le job `J0_kafka_fichiers` consomme.

**Il y a eu 6 830 incendies en 2026 ?**
Non : 6 830 détections de feu, réparties sur 236 jours. Un même incendie donne plusieurs points chauds, et plusieurs satellites le revoient. Notre source ne permet pas de compter les incendies un par un.

**Pourquoi 636 jours-zone avec feu, alors qu'une année a 365 jours ?**
Un jour-zone est un jour compté dans une zone. Avec six zones, une année en compte 6 × 365 = 2 190. Si trois zones ont un feu le même jour, cela fait trois jours-zone mais un seul jour avec feu. En 2026 : 636 jours-zone, 236 jours du calendrier. L'indice prévoit le danger par zone et par jour, donc il se vérifie dans la même unité.

**Zéro détection, est-ce toujours une bonne nouvelle ?**
Seulement si la collecte fonctionne. Si la dernière collecte a plus de 24 h, la carte passe au gris (« Non vérifiable ») au lieu du vert : on ne rassure pas le décideur avec une donnée qui manque.

**Est-ce du temps réel ?**
Du temps quasi réel. Les satellites passent quelques fois par jour et la NASA publie avec un délai ; la chaîne l'interroge plusieurs fois par jour. Aller plus vite n'apporterait pas de donnée plus fraîche.

**Que se passe-t-il si la NASA ne répond pas ?**
L'appel est réessayé, un avertissement est journalisé et affiché dans le résumé du passage, les données existantes sont conservées. Le bandeau de Power BI passe à « en retard » si la dernière mise à jour est trop ancienne.

**À quelle fréquence la chaîne passe-t-elle ?**
Environ toutes les 6 h. Un passage est proposé toutes les heures, mais GitHub n'exécute les tâches planifiées qu'au mieux de ses ressources ; le tableau de bord signale un retard au-delà de 12 h. Aucune détection n'est perdue : chaque passage relit les quatorze derniers jours et rattrape ce qui manquait. La page Qualité affiche l'écart réel. Pour une fréquence garantie, il suffirait de déclencher le même flux depuis un ordonnanceur externe, sans changer la chaîne.

**Quelles sont les limites ?**
Trois années et six zones ; la cible est une détection satellitaire (feux sous nuages non vus, brûlages agricoles comptés) ; à l'intérieur d'une même zone et d'un même mois l'AUC n'est que de 0,656, donc l'essentiel du pouvoir vient du lieu et de la saison ; le modèle de propagation a été appris sur des feux américains.

**Pourquoi Kanban alors que le plan indique Scrum ?**
Nous avons comparé les deux. À deux personnes, sans Product Owner ni Scrum Master distincts, Scrum aurait été appliqué de façon artificielle. Kanban correspond à la façon dont nous avons réellement travaillé ; nous avons gardé de Scrum l'idée d'un point régulier avec l'encadrante, à la fin de chaque phase.

**Pourquoi rien n'est-il planifié du 7 au 12 décembre sur le Gantt ?**
Aucune tâche planifiée ne couvre cette semaine, entre la phase 2 et la phase 3. (À compléter par ce que vous avez réellement fait cette semaine-là.)

**Le simulateur est-il fiable ? D'où viennent ses formules ?**
Non, il n'est pas validé, et la page le dit. Comparé à 30 feux réels choisis par une règle fixée d'avance, tous par vent inférieur à 20 km/h, il a surestimé la surface 30 fois sur 30, d'un facteur médian de 52, et sa direction ne valait pas mieux que le hasard. Il ne répond donc plus sous 20 km/h ni quand la végétation est trop humide, comme le recommandent les auteurs de la formule : en saison 2026, 13 journées-zone sur 918 seulement remplissaient ces conditions. Au-dessus, il n'a été comparé à aucun feu tunisien. Les trois relations sont publiées : la règle des 10 % du vent (Cruz et Alexander, 2019, établie sur 118 feux de forêt et de maquis), la fonction d'humidité du projet Vesta (Gould et al., 2007) et l'ellipse de la méthode canadienne (Forestry Canada, 1992). Limites à dire nous-mêmes : météo supposée constante, pas de relief, pas de végétation, pas de moyens de lutte, relations établies en Australie et en Amérique du Nord et non calées sur des feux tunisiens. Avec la météo du jour, il prend le vent maximal et l'humidité minimale : c'est donc une estimation prudente.

**Pourquoi la page des scénarios est-elle masquée ?**
Parce que le modèle n'est pas validé. Ses résultats sont reproductibles : avec les poids et les fichiers d'origine, les 136 surfaces sont retrouvées exactement. Mais 14 simulations sur 17 ne montrent aucune croissance (seul un vent fort ou très fort fait grandir le feu, et pas partout), et aucune n'a été comparée à un feu réel. De plus, les départs ne contiennent que les détections de Suomi NPP ; avec les trois satellites, la surface de départ change jusqu'à 600 ha. Les scénarios viennent du modèle d'apprentissage profond, calculé hors ligne sur des départs de feu réels et stocké dans l'entrepôt. Le simulateur est calculé dans Power BI au moment où le décideur pose sa question, pour n'importe quel lieu. Il ne remplace pas le modèle : il répond tout de suite, avec moins de finesse.

**Pourquoi la carte n'est-elle pas une carte Power BI classique ?**
Pour qu'elle s'affiche partout, y compris dans un rapport publié sur le web, et pour avoir une vraie image satellite comme sur le site FIRMS de la NASA. En contrepartie, on ne peut pas zoomer dans l'image.

**Une simulation n'est pas une donnée réelle : pourquoi une table de faits ?**
Une table de faits enregistre les mesures d'un processus ; ce processus peut être un calcul. Les entrepôts de gestion stockent ainsi des budgets et des prévisions à côté du réalisé. La règle à respecter est de ne jamais les mélanger : nos faits simulés sont dans une étoile séparée (visible dans la vue de modèle de Power BI), aucune mesure ne les additionne aux détections réelles, et seule la page « Scénarios de propagation » les lit.

## 7. Où trouver les preuves

| Affirmation | Preuve |
|---|---|
| Résultats de l'indice | `recherche/etude_idf.py`, `recherche/resultats_etude.json`, `data/verification/*.csv` |
| Calcul dans Talend | `talend/routines/FireRoutines.java` (section IDF), tMap de `J3_f_meteo_jour` |
| Archivage et vérification | `sql/09_multisatellite_verification.sql` : `dwh.f_prevision_idf`, `dwh.v_fiabilite_echeance`, `dwh.fn_boucle_verification` |
| Kafka | `talend/routines/FireFlux.java`, `talend/code_tjava/`, `deploy/docker-compose.yml` |
| Automatisation | `.github/workflows/temps_reel.yml`, onglet Actions du dépôt |
| Reconstruction sans Studio | `etl/construire.py` |
| Tableaux de bord | `powerbi/FireWatchBI.pbip`, `powerbi/_generateur/generer_pbip.py` |
