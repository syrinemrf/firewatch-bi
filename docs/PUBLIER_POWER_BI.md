# Ouvrir, actualiser et publier le rapport Power BI

Le rapport est le projet `powerbi/FireWatchBI.pbip` (8 pages, 29 tables, 137 mesures). Il est généré par
`powerbi/_generateur/generer_pbip.py` : pour le modifier, changer le générateur puis relancer
`python powerbi/_generateur/generer_pbip.py`. Ne pas retoucher les fichiers générés à la main.

## 1. Ouvrir et actualiser dans Power BI Desktop

1. Ouvrir `powerbi/FireWatchBI.pbip` avec Power BI Desktop.
2. Cliquer sur **Actualiser** (onglet Accueil).
3. À la première actualisation, Power BI demande les identifiants de la base :
   choisir **Base de données**, saisir l'utilisateur et le mot de passe de Neon
   (ils sont dans `secrets/neon_url.txt`, entre `//` et `@`, séparés par `:`), niveau : le serveur.
   Sur ce poste ils sont déjà enregistrés.
4. L'actualisation dure moins d'une minute. Le bandeau vert « Données à jour » confirme le résultat.

Le serveur et la base sont deux paramètres du modèle (`Serveur`, `Base`) : Accueil > Transformer les données > Modifier les paramètres.

## 2. Publier dans le service Power BI

Il faut un compte professionnel ou scolaire (le compte ITBS).

1. Dans Power BI Desktop : **Fichier > Enregistrer sous** et choisir le format `.pbix` si le service refuse le projet, sinon publier directement.
2. **Accueil > Publier**, se connecter, choisir l'espace de travail (« Mon espace de travail » convient).
3. Dans le service (app.powerbi.com) : ouvrir les **paramètres du modèle sémantique** FireWatchBI.
   - **Informations d'identification de la source de données** : modifier, méthode **De base**, utilisateur et mot de passe Neon, niveau de confidentialité « Organisationnel ».
     Neon est une base en ligne : aucune passerelle n'est nécessaire.
   - **Actualisation planifiée** : activer, fuseau « (UTC+01:00) Afrique centrale de l'Ouest », jusqu'à 8 horaires par jour avec une licence Pro
     (par exemple 06:00, 08:00, 10:00, 12:00, 14:00, 16:00, 18:00, 20:00).

## 3. Rendre le rapport public (« Publier sur le web »)

1. Ouvrir le rapport dans le service : **Fichier > Incorporer le rapport > Publier sur le web (public)**.
2. Copier le lien obtenu. Toute personne qui a le lien voit le rapport, sans compte.
3. Cette option demande une licence Pro (un essai gratuit de 60 jours existe) et doit être autorisée par l'administrateur du compte.
   Si elle est grisée, le compte de l'établissement ne l'autorise pas : utiliser alors le partage par lien interne ou présenter depuis Power BI Desktop.

Les données sont publiques (NASA, Open-Meteo) : la publication sur le web ne pose pas de problème de confidentialité.

## 4. Vérifier après publication

- Le bandeau de la première page indique la date de dernière mise à jour.
- Page « Qualité et chaîne de collecte » : nombre de passages par jour et contrôles croisés.
- Page « Prévision à sept jours » : changer le seuil d'alerte et vérifier que le plan de mobilisation suit.
