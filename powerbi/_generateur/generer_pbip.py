# -*- coding: utf-8 -*-
"""Génère le projet Power BI (format PBIP : modèle TMDL + rapport PBIR) de FireWatch BI.

Usage : python generer_pbip.py            (écrit ../FireWatchBI.pbip et ses deux dossiers)

Le modèle importe les vues du schéma dwh depuis Neon (paramètres Serveur et Base).
Les identifiants ne sont jamais écrits ici : Power BI Desktop les demande au premier
actualisation et les garde dans son propre coffre.
Relancer ce script écrase FireWatchBI.Report et FireWatchBI.SemanticModel.
"""
import hashlib
import json
import os
import re
import sys
import shutil
import uuid
from pathlib import Path

ICI = Path(__file__).resolve().parent
SORTIE = ICI.parent
NOM = "FireWatchBI"
RAPPORT = SORTIE / f"{NOM}.Report"
MODELE = SORTIE / f"{NOM}.SemanticModel"

SERVEUR = "ep-royal-wave-bewv1q0q-pooler.c-9.us-east-2.aws.neon.tech"
BASE = "neondb"
DEPART_DEFAUT = "02/07/2024 · N2"   # départ de simulation affiché par défaut

sys.path.insert(0, str(ICI))
from carte_satellite import emprise, position_accueil   # bornes géographiques des fonds de carte satellite

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric"
NS = uuid.UUID("6f1c2a52-4b0e-4c39-9b55-0a1f5e0c7d11")


def tag(*cles):
    return str(uuid.uuid5(NS, "/".join(cles)))


def ident(*cles):
    return hashlib.md5("/".join(cles).encode("utf-8")).hexdigest()[:20]


def ecrire(chemin, contenu):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(contenu, str):
        contenu = json.dumps(contenu, ensure_ascii=False, indent=2)
    chemin.write_text(contenu, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------------------
# Couleurs (reprises du tableau de bord Streamlit)
# ---------------------------------------------------------------------------
COULEUR_CLASSE = {"très faible": "#F1EEE8", "faible": "#F0D3B4", "modéré": "#DFA066",
                  "élevé": "#B4441B", "très élevé": "#7A2414"}
ACCENT, EAU, NEUTRE, TEXTE, FOND = "#B4441B", "#3B7E8C", "#8A9199", "#2B2B2B", "#F6F3EF"
VERT, ORANGE, ROUGE = "#2E7D5B", "#9A6700", "#A62B1F"
# Code couleur d'état (toujours accompagné d'un mot) : gris = non vérifiable, vert = normal, ambre = à surveiller, rouge = agir
GRIS_ETAT, ARDOISE = "#5A6B7B", "#3D4F60"
COULEUR_ETAT = {0: GRIS_ETAT, 1: VERT, 2: ORANGE, 3: ROUGE}
GRIS_DOUX, GRILLE = "#6B6B6B", "#E8E4DF"

# ---------------------------------------------------------------------------
# Modèle sémantique
# ---------------------------------------------------------------------------
# type M -> (type M, dataType TMDL, formatString, summarizeBy)
TYPES = {
    "int": ("Int64.Type", "int64", "0", "none"),
    "num": ("type number", "double", "#,0.00", "none"),
    "txt": ("type text", "string", None, "none"),
    "bool": ("type logical", "boolean", None, "none"),
    "date": ("type date", "dateTime", "dd/mm/yyyy", "none"),
    "dt": ("type datetime", "dateTime", "dd/mm/yyyy hh:nn", "none"),
}

ZONES_NOMS = {"N1": "Jendouba sud", "N2": "Béja", "N3": "Nabeul ouest",
              "N4": "Jendouba nord", "N5": "Bizerte", "N6": "Cap Bon"}

# Localités proposées comme lieu de départ et suivies par le simulateur (coordonnées GeoNames, CC BY 4.0)
LOCALITES = [
    ("Aïn Draham", 36.779, 8.687), ("Ariana", 36.860, 10.193), ("Béja", 36.726, 9.182), ("Ben Arous", 36.755, 10.222),
    ("Bizerte", 37.274, 9.874), ("Bou Arada", 36.353, 9.622), ("Bou Ficha", 36.300, 10.455), ("Bou Salem", 36.607, 8.970),
    ("El Alia", 37.169, 10.035), ("El Fahs", 36.374, 9.907), ("El Haouaria", 37.050, 11.014), ("Enfidha", 36.135, 10.381),
    ("Gaâfour", 36.320, 9.324), ("Ghardimaou", 36.448, 8.441), ("Grombalia", 36.599, 10.500), ("Hammam-Lif", 36.729, 10.342),
    ("Hammamet", 36.400, 10.617), ("Jedeïda", 36.831, 9.924), ("Jendouba", 36.501, 8.780), ("Kélibia", 36.848, 11.094),
    ("Korba", 36.579, 10.859), ("La Marsa", 36.878, 10.325), ("Le Kef", 36.174, 8.705), ("Manouba", 36.810, 10.096),
    ("Mateur", 37.040, 9.666), ("Medjez el-Bab", 36.650, 9.612), ("Menzel Bourguiba", 37.154, 9.786),
    ("Menzel Bouzelfa", 36.683, 10.584), ("Menzel Temime", 36.782, 10.988), ("Nabeul", 36.456, 10.738),
    ("Ras Jebel", 37.216, 10.125), ("Siliana", 36.085, 9.371), ("Soliman", 36.696, 10.492), ("Tabarka", 36.954, 8.758),
    ("Takelsa", 36.783, 10.633), ("Tebourba", 36.829, 9.839), ("Téboursouk", 36.457, 9.248), ("Testour", 36.551, 9.443),
    ("Tunis", 36.819, 10.166), ("Zaghouan", 36.403, 10.143),
]
DEPART_SIM_DEFAUT = "Aïn Draham"
# Réglages d'illustration (capture du rapport) : FW_DEMO=1 ouvre le simulateur sur une journée d'été sèche et ventée
DEMO = dict(mode="Réglage manuel", vent=40, humidite=20, temperature=35) if os.environ.get("FW_DEMO") else {}
# Contours du simulateur : du jaune pâle (première heure) à l'orange vif (douze heures), lisibles sur l'image satellite
COULEUR_CONTOUR = {"Départ": "#FFFFFF", "En 1 h": "#FFF59D", "En 2 h": "#FFD54F", "En 3 h": "#FFB300",
                   "En 6 h": "#FF8F00", "En 12 h": "#FF5722"}
RATIO_ZOOM = 1.92     # largeur / hauteur de la zone de tracé du plan du front (échelle égale sur les deux axes)

# Chaque table : schéma, vue, colonnes [(nom, type, options)], étapes M ajoutées, colonnes ajoutées
TABLES = {
    "Dates": dict(schema="dwh", vue="d_date", cols=[
        ("date_jour", "date", dict(isKey=True)), ("annee", "int", dict(fmt="0")),
        ("trimestre", "int", {}), ("mois", "int", {}), ("nom_mois", "txt", dict(sortBy="mois")),
        ("jour_mois", "int", {}),
    ], filtre='each [date_jour] <= Date.AddDays(Date.From(DateTimeZone.UtcNow()), 20)',
        ajouts=[("jour", "txt", 'each Date.ToText([date_jour], "ddd dd/MM/yy", "fr-FR")', dict(sortBy="date_jour")),
                ("jour_court", "txt", 'each Date.ToText([date_jour], "ddd dd/MM", "fr-FR")', dict(sortBy="date_jour")),
                ("mois_court", "txt", 'each {"janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."}{[mois] - 1}', dict(sortBy="mois")),
                ("mois_annee", "txt", 'each Date.ToText([date_jour], "MMM yyyy", "fr-FR")', dict(sortBy="cle_mois")),
                ("cle_mois", "int", 'each [annee] * 100 + [mois]', dict(hidden=True))],
        table_opts=dict(dataCategory="Time")),
    "Zones": dict(schema="dwh", vue="d_zone", cols=[
        ("zone_code", "txt", {}), ("latitude_meteo", "num", dict(cat="Latitude", fmt="0.00")),
        ("longitude_meteo", "num", dict(cat="Longitude", fmt="0.00")),
    ], ajouts=[("nom", "txt", "each " + "".join(
        f'if [zone_code] = "{c}" then "{n}" else ' for c, n in ZONES_NOMS.items()) + '[zone_code]', {}),
               ("zone", "txt", 'each [zone_code] & " · " & [nom]', dict(sortBy="zone_code"))]),
    "Detections": dict(schema="dwh", vue="v_detection_retenue", cols=[
        ("detection_key", "int", {}), ("date_jour", "date", {}), ("zone_code", "txt", {}),
        ("observation_utc", "dt", {}), ("latitude", "num", dict(cat="Latitude", fmt="0.000")),
        ("longitude", "num", dict(cat="Longitude", fmt="0.000")), ("frp_mw", "num", dict(fmt="#,0.0")),
        ("bright_ti4_k", "num", dict(fmt="0.0")), ("confiance_niveau", "txt", {}),
        ("type_libelle", "txt", {}), ("jour_nuit", "txt", {}), ("est_confiance_elevee", "int", {}),
        ("flux_origine", "txt", {}), ("satellite", "txt", {}), ("heure_key", "int", dict(hidden=True)),
    ], ajouts=[("moment", "txt", 'each if [jour_nuit] = "N" then "Nuit" else "Jour"', {})]),
    "Heures": dict(schema="dwh", vue="d_heure", cols=[
        ("heure_key", "int", dict(hidden=True)), ("heure_utc", "int", dict(fmt="0")),
        ("libelle", "txt", dict(sortBy="heure_key")), ("tranche", "txt", {}),
    ]),
    "JourZone": dict(schema="dwh", vue="v_danger_jour", cols=[
        ("date_jour", "date", {}), ("zone_code", "txt", {}), ("statut_meteo", "txt", {}),
        ("tmax_c", "num", dict(fmt="0.0")), ("humidite_min_pct", "num", dict(fmt="0")),
        ("pluie_mm", "num", dict(fmt="0.0")), ("vent_max_kmh", "num", dict(fmt="0")),
        ("vent_secteur", "txt", {}), ("score_vigilance", "int", {}), ("vpd_hpa", "num", dict(fmt="0.0")),
        ("indice_hdw", "num", dict(fmt="0")), ("jours_secs_consecutifs", "int", {}),
        ("probabilite_feu", "num", dict(fmt="0.0%")), ("classe_danger", "txt", dict(sortBy="ordre_classe")),
        ("facteur_principal", "txt", {}), ("nb_detections", "int", {}), ("frp_total_mw", "num", dict(fmt="#,0")),
        ("jour_avec_feu", "bool", {}), ("probabilite_climatologie", "num", dict(fmt="0.0%")),
        ("probabilite_decision", "num", dict(fmt="0.0%")), ("classe_decision", "txt", dict(sortBy="ordre_decision")),
        ("echeance_j", "int", {}),
    ], ajouts=[("ordre_classe", "int", 'each List.PositionOf({"très faible","faible","modéré","élevé","très élevé"}, [classe_danger])', dict(hidden=True)),
               ("ordre_decision", "int", 'each List.PositionOf({"très faible","faible","modéré","élevé","très élevé"}, [classe_decision])', dict(hidden=True))]),
    "FiabiliteEcheance": dict(schema="dwh", vue="v_fiabilite_origine", cols=[
        ("origine", "txt", {}), ("annee", "int", dict(fmt="0")), ("echeance_j", "int", {}), ("nb_previsions", "int", dict(fmt="#,0")),
        ("nb_jours_feu", "int", dict(fmt="#,0")), ("probabilite_annoncee", "num", dict(fmt="0.0%")),
        ("frequence_observee", "num", dict(fmt="0.0%")), ("biais", "num", dict(fmt="+0.0%;-0.0%;0.0%")),
        ("brier", "num", dict(fmt="0.000")), ("brier_climatologie", "num", dict(fmt="0.000")),
        ("auc", "num", dict(fmt="0.000")),
    ], filtre='each [origine] = "RECONSTITUEE" and [annee] = 2026',      # coefficients appris sur 2024-2025 ; J+0 exclu par la vue
        ajouts=[("echeance", "txt", 'each "J+" & Text.From([echeance_j])', dict(sortBy="echeance_j"))]),
    "FiabiliteDirect": dict(schema="dwh", vue="v_fiabilite_origine", cols=[
        ("origine", "txt", {}), ("annee", "int", dict(fmt="0")), ("echeance_j", "int", {}), ("nb_previsions", "int", dict(fmt="#,0")),
        ("nb_jours_feu", "int", dict(fmt="#,0")), ("premier_jour", "date", {}), ("dernier_jour", "date", {}),
        ("brier", "num", dict(fmt="0.000")), ("brier_climatologie", "num", dict(fmt="0.000")),
    ], filtre='each [origine] = "OPERATIONNELLE"'),
    "FiabiliteClasse": dict(schema="dwh", vue="v_fiabilite_classe_origine", cols=[
        ("origine", "txt", {}), ("annee", "int", dict(fmt="0")), ("echeance_j", "int", {}), ("classe_danger", "txt", dict(sortBy="ordre_classe")),
        ("nb_previsions", "int", dict(fmt="#,0")), ("probabilite_annoncee", "num", dict(fmt="0.0%")),
        ("frequence_observee", "num", dict(fmt="0.0%")), ("nb_jours_feu", "int", dict(fmt="#,0")),
    ], filtre='each [origine] = "RECONSTITUEE" and [annee] = 2026',
        ajouts=[("ordre_classe", "int", 'each List.PositionOf({"très faible","faible","modéré","élevé","très élevé"}, [classe_danger])', dict(hidden=True))]),
    "GardeFou": dict(schema="dwh", vue="v_garde_fou", cols=[
        ("date_calcul", "date", {}), ("fenetre_debut", "date", {}), ("fenetre_fin", "date", {}),
        ("nb_previsions", "int", dict(fmt="#,0")), ("probabilite_moy", "num", dict(fmt="0.0%")),
        ("frequence_obs", "num", dict(fmt="0.0%")), ("biais", "num", dict(fmt="+0.0%;-0.0%;0.0%")),
        ("z_biais", "num", dict(fmt="0.0")), ("correction_logit", "num", dict(fmt="0.00")), ("etat", "txt", {}),
    ], ajouts=[("decision", "txt", 'each if Text.StartsWith([etat], "indice fiable") then "biais non significatif, aucune correction" else [etat]', {})]),
    "Satellites": dict(schema="dwh", vue="v_couverture_satellite", cols=[
        ("satellite_code", "txt", {}), ("satellite", "txt", {}), ("nb_detections", "int", dict(fmt="#,0")),
        ("nb_retenues", "int", dict(fmt="#,0")), ("premiere_observation", "dt", {}), ("derniere_observation", "dt", {}),
        ("jours_depuis_derniere", "num", dict(fmt="0.0")), ("etat", "txt", {}),
    ]),
    "Continuite": dict(schema="dwh", vue="v_continuite_collecte", cols=[
        ("jour", "date", {}), ("nb_passages", "int", {}), ("intervalle_max_h", "num", dict(fmt="0.0")),
        ("dernier_passage", "dt", {}),
    ], filtre='each [jour] >= Date.AddDays(Date.From(DateTimeZone.UtcNow()), -30)'),
    "Seuil": dict(m='''let
    Source = Table.FromColumns({List.Transform({1..12}, each Number.Round(_ * 0.05, 2))}, type table [seuil = number])
in
    Source''', cols=[("seuil", "num", dict(fmt="0%"))]),
    # Jour de référence choisi par l'utilisateur (par défaut le jour de la dernière actualisation) : permet de rejouer un jour passé.
    # La table s'arrête à ce jour : le sélecteur montre donc exactement le jour du danger affiché, jamais un jour de prévision.
    "Reference": dict(m='''let
    Auj = Date.From(DateTimeZone.SwitchZone(DateTimeZone.UtcNow(), 1)),
    Source = Table.SelectRows(Table.Distinct(Table.SelectColumns(JourZone, {"date_jour"})), each [date_jour] <= Auj),
    Tri = Table.Sort(Source, {{"date_jour", Order.Ascending}}),
    Renomme = Table.RenameColumns(Tri, {{"date_jour", "date_ref"}}),
    Types = Table.TransformColumnTypes(Renomme, {{"date_ref", type date}})
in
    Types''', cols=[("date_ref", "date", {})]),
    # --- Simulateur de propagation : tables de paramètres, sans lien avec l'entrepôt ---
    "Localites": dict(m="let\n    Source = #table(type table [nom = text, latitude = number, longitude = number], {\n"
                        + ",\n".join(f'        {{"{n}", {la}, {lo}}}' for n, la, lo in LOCALITES)
                        + "})\nin\n    Source",
                      cols=[("nom", "txt", {}), ("latitude", "num", dict(fmt="0.000")), ("longitude", "num", dict(fmt="0.000"))]),
    "Departs": dict(m='''let
    Lieux = Table.FromRecords(Table.TransformRows(Localites, each [type = "Localité", libelle = [nom], latitude = [latitude], longitude = [longitude]]),
        type table [type = text, libelle = text, latitude = number, longitude = number]),
    Recents = Table.FirstN(Table.Sort(Detections, {{"observation_utc", Order.Descending}}), 8),
    Vues = Table.FromRecords(Table.TransformRows(Recents, each [type = "Détection récente",
        libelle = "Détection du " & DateTime.ToText([observation_utc], "dd/MM/yyyy HH:mm") & " · " & [zone_code],
        latitude = [latitude], longitude = [longitude]]),
        type table [type = text, libelle = text, latitude = number, longitude = number]),
    Union = Table.Distinct(Table.Combine({Vues, Lieux}), {"libelle"}),
    Index = Table.AddIndexColumn(Union, "ordre", 1, 1, Int64.Type)
in
    Index''', cols=[("type", "txt", {}), ("libelle", "txt", dict(sortBy="ordre")), ("latitude", "num", dict(fmt="0.000")),
                    ("longitude", "num", dict(fmt="0.000")), ("ordre", "int", dict(hidden=True))]),
    "Front": dict(m='''let
    Echeances = {1, 2, 3, 6, 12},
    Angles = List.Transform({0..71}, each _ * 5),
    Contours = List.Combine(List.Transform(Echeances, (e) => List.Transform(Angles, (a) => [type = "contour", echeance_h = e, angle_deg = a]))),
    Depart = {[type = "depart", echeance_h = 0, angle_deg = 0]},
    Points = Table.FromRecords(Depart & Contours, type table [type = text, echeance_h = Int64.Type, angle_deg = Int64.Type]),
    Libelle = Table.AddColumn(Points, "contour", each if [type] = "depart" then "Départ" else "En " & Text.From([echeance_h]) & " h", type text),
    Ordre = Table.AddColumn(Libelle, "ordre", each [echeance_h], Int64.Type),
    Index = Table.AddIndexColumn(Ordre, "point_id", 1, 1, Int64.Type)
in
    Index''', cols=[("type", "txt", {}), ("echeance_h", "int", {}), ("angle_deg", "int", {}),
                    ("contour", "txt", dict(sortBy="ordre")), ("ordre", "int", dict(hidden=True)),
                    ("point_id", "int", {})]),
    "SourceMeteo": dict(m='''let
    Source = #table(type table [mode = text, ordre = Int64.Type], {{"Météo du jour", 1}, {"Réglage manuel", 2}})
in
    Source''', cols=[("mode", "txt", dict(sortBy="ordre")), ("ordre", "int", dict(hidden=True))]),
    "Vent": dict(m='''let
    Source = Table.FromColumns({List.Transform({1..18}, each _ * 5)}, type table [vent_kmh = number])
in
    Source''', cols=[("vent_kmh", "num", dict(fmt="0"))]),
    "DirectionVent": dict(m='''let
    Source = #table(type table [secteur = text, degres = number], {{"Nord", 0}, {"Nord-est", 45}, {"Est", 90}, {"Sud-est", 135},
        {"Sud", 180}, {"Sud-ouest", 225}, {"Ouest", 270}, {"Nord-ouest", 315}})
in
    Source''', cols=[("secteur", "txt", dict(sortBy="degres")), ("degres", "num", dict(fmt="0", hidden=True))]),
    "Humidite": dict(m='''let
    Source = Table.FromColumns({List.Transform({2..19}, each _ * 5)}, type table [humidite_pct = number])
in
    Source''', cols=[("humidite_pct", "num", dict(fmt="0"))]),
    "Temperature": dict(m='''let
    Source = Table.FromColumns({List.Transform({1..9}, each _ * 5)}, type table [temperature_c = number])
in
    Source''', cols=[("temperature_c", "num", dict(fmt="0"))]),
    "Simulations": dict(schema="dwh", vue="v_simulation_resume", cols=[
        ("execution_code", "txt", {}), ("scenario_code", "txt", {}), ("scenario_libelle", "txt", {}),
        ("zone_depart", "txt", {}), ("date_ref", "date", {}), ("nb_detections_depart", "int", {}),
        ("surface_finale_ha", "num", dict(fmt="#,0")), ("facteur_croissance_final", "num", dict(fmt="0.0")),
        ("distance_max_km", "num", dict(fmt="0.0")), ("perimetre_km", "num", dict(fmt="0.0")),
        ("jour_extinction", "int", {}),
    ], ajouts=[("depart", "txt", 'each Date.ToText([date_ref], "dd/MM/yyyy") & " · " & [zone_depart]', {})]),
    "SimulationPas": dict(schema="dwh", vue="v_simulation_pas", cols=[
        ("execution_code", "txt", {}), ("indice_pas", "int", {}), ("date_pas", "date", {}),
        ("surface_depuis_depart_ha", "num", dict(fmt="#,0")), ("increment_ha", "num", dict(fmt="#,0")),
        ("vitesse_propagation_ha_j", "num", dict(fmt="#,0")), ("distance_max_km", "num", dict(fmt="0.0")),
        ("vent_kmh", "num", dict(fmt="0")), ("est_eteint", "int", {}),
    ]),
    "SimulationShap": dict(schema="dwh", vue="v_simulation_shap", cols=[
        ("execution_code", "txt", {}), ("libelle", "txt", {}), ("valeur_entree", "num", dict(fmt="0.0")),
        ("shap_ha", "num", dict(fmt="#,0")), ("abs_shap_ha", "num", dict(fmt="#,0")), ("rang", "int", {}),
    ]),
    "Fraicheur": dict(schema="dwh", vue="v_fraicheur", cols=[
        ("derniere_maj_reussie", "dt", {}), ("derniere_detection", "dt", {}),
        ("derniere_reanalyse", "date", {}), ("nb_lots_en_echec", "int", {}),
    ]),
    "Lots": dict(schema="dwh", vue="v_kpi_technique", cols=[
        ("lot_id", "int", {}), ("job", "txt", {}), ("flux", "txt", {}), ("debut", "dt", {}),
        ("statut", "txt", {}), ("duree_s", "num", dict(fmt="0")), ("lignes_lues", "int", dict(fmt="#,0")),
        ("lignes_chargees", "int", dict(fmt="#,0")), ("lignes_rejetees", "int", dict(fmt="#,0")),
    ], ajouts=[("source", "txt", 'each if [flux] = "ARCHIVE_SP" then "Détections NASA, archives" else if [flux] = "NRT" then "Détections NASA, temps réel" '
                                 'else if [flux] = "METEO_ARCHIVE" then "Météo Open-Meteo" else if [flux] = "SIMULATION" then "Simulations" else [flux]', {}),
               ("resultat", "txt", 'each if [statut] = "SUCCES" then "Réussi" else if [statut] = "ECHEC" then "Échec" else "En cours"', {})]),
    "Rejets": dict(schema="ops", vue="rejet", cols=[
        ("rejet_id", "int", {}), ("lot_id", "int", {}), ("job", "txt", {}), ("cible", "txt", {}),
        ("cause", "txt", {}), ("rejete_le", "dt", {}),
    ]),
    "Controles": dict(schema="dwh", vue="v_controle_qualite", cols=[
        ("controle", "txt", {}), ("execute_le", "dt", {}), ("ecarts", "int", {}),
        ("total", "int", dict(fmt="#,0")), ("statut", "txt", {}),
    ], ajouts=[("regle", "txt", 'each if Text.StartsWith([controle], "R9") then "Exclusion des sources fixes" else if Text.StartsWith([controle], "R12") then "Limite du territoire tunisien" '
                                'else if Text.StartsWith([controle], "Mesure est_retenue") then "Détection retenue ou non" else [controle]', {}),
               ("resultat", "txt", 'each if [statut] = "CONFORME" then "Conforme" else "Écart"', {})]),
    "QualiteDetections": dict(schema="dwh", vue="v_qualite_detection", cols=[
        ("type_libelle", "txt", {}), ("confiance_niveau", "txt", {}), ("est_dans_pays", "bool", {}),
        ("nb_detections", "int", dict(fmt="#,0")), ("nb_retenues", "int", dict(fmt="#,0")),
    ], ajouts=[("en_tunisie", "txt", 'each if [est_dans_pays] then "Oui" else "Non"', {}),
               ("motif", "txt", 'each if not [est_dans_pays] then "Exclue : hors de Tunisie" else if Text.StartsWith([type_libelle], "autre source") then "Exclue : source fixe (industrie)" '
                                'else if Text.StartsWith([type_libelle], "en mer") then "Exclue : en mer" else "Retenue"', {})]),
}

RELATIONS = [
    ("Detections", "date_jour", "Dates", "date_jour"),
    ("Detections", "zone_code", "Zones", "zone_code"),
    ("Detections", "satellite", "Satellites", "satellite"),
    ("Detections", "heure_key", "Heures", "heure_key"),
    ("JourZone", "date_jour", "Dates", "date_jour"),
    ("JourZone", "zone_code", "Zones", "zone_code"),
    ("SimulationPas", "execution_code", "Simulations", "execution_code"),
    ("SimulationShap", "execution_code", "Simulations", "execution_code"),
]

# Les heures sont stockées en UTC : on les convertit en heure de Tunis (UTC+1, sans heure d'été).
# Le connecteur PostgreSQL rend ces heures soit avec leur fuseau, soit dans l'heure locale du poste
# (UTC dans le service Power BI) : DateTimeZone.From traite les deux cas avant le passage à UTC+1.
CONV_HEURE = ('each if _ = null then null else '
              'DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.From(_), 1))')


def requete_m(nom, t):
    if "m" in t:          # requête M écrite à la main (table de paramètres)
        return "\n".join("\t\t\t\t" + l for l in t["m"].split("\n"))
    cols = [c[0] for c in t["cols"]]
    liste = ", ".join(f'"{c}"' for c in cols)
    etapes = [
        f'Source = PostgreSQL.Database(Serveur, Base)',
        f'Vue = Source{{[Schema="{t["schema"]}", Item="{t["vue"]}"]}}[Data]',
        f'Colonnes = Table.SelectColumns(Vue, {{{liste}}})',
    ]
    prec = "Colonnes"
    heures = [c for c, ty, _ in t["cols"] if ty == "dt"]
    if heures:
        conv = ", ".join(f'{{"{c}", {CONV_HEURE}, type datetime}}' for c in heures)
        etapes.append(f"Heures = Table.TransformColumns({prec}, {{{conv}}})")
        prec = "Heures"
    dates = [c for c, ty, _ in t["cols"] if ty == "date"]
    if dates:
        conv = ", ".join(f'{{"{c}", each if _ = null then null else Date.From(_), type date}}' for c in dates)
        etapes.append(f"TypesDates = Table.TransformColumns({prec}, {{{conv}}})")
        prec = "TypesDates"
    autres = [(c, ty) for c, ty, _ in t["cols"] if ty not in ("dt", "date")]
    if autres:
        conv = ", ".join(f'{{"{c}", {TYPES[ty][0]}}}' for c, ty in autres)
        etapes.append(f"Types = Table.TransformColumnTypes({prec}, {{{conv}}})")
        prec = "Types"
    if t.get("filtre"):
        etapes.append(f"Filtre = Table.SelectRows({prec}, {t['filtre']})")
        prec = "Filtre"
    for i, (c, ty, expr, _o) in enumerate(t.get("ajouts", [])):
        etapes.append(f'Ajout{i} = Table.AddColumn({prec}, "{c}", {expr}, {TYPES[ty][0]})')
        prec = f"Ajout{i}"
    corps = ",\n".join("\t\t\t\t    " + e for e in etapes)
    return f"\t\t\t\tlet\n{corps}\n\t\t\t\tin\n\t\t\t\t    {prec}"


def q(nom):
    """Nom TMDL entre apostrophes si nécessaire."""
    if nom.replace("_", "").isalnum() and nom.isascii() and not nom[0].isdigit():
        return nom
    return "'" + nom.replace("'", "''") + "'"


def tmdl_table(nom, t):
    lignes = [f"table {q(nom)}", f"\tlineageTag: {tag('table', nom)}"]
    if t.get("table_opts", {}).get("dataCategory"):
        lignes.append(f"\tdataCategory: {t['table_opts']['dataCategory']}")
    lignes.append("")
    toutes = [(c, ty, o) for c, ty, o in t["cols"]] + [(c, ty, o) for c, ty, _e, o in t.get("ajouts", [])]
    for c, ty, o in toutes:
        _m, dt, fmt, summ = TYPES[ty]
        fmt = o.get("fmt", fmt)
        lignes.append(f"\tcolumn {q(c)}")
        lignes.append(f"\t\tdataType: {dt}")
        if o.get("isKey"):
            lignes.append("\t\tisKey")
        if fmt:
            lignes.append(f"\t\tformatString: {fmt}")
        if o.get("hidden") or c.endswith("_key") or c in ("execution_code", "lot_id", "rejet_id"):
            lignes.append("\t\tisHidden")
        if o.get("cat"):
            lignes.append(f"\t\tdataCategory: {o['cat']}")
        lignes.append(f"\t\tlineageTag: {tag('col', nom, c)}")
        lignes.append(f"\t\tsummarizeBy: {summ}")
        lignes.append(f"\t\tsourceColumn: {c}")
        if o.get("sortBy"):
            lignes.append(f"\t\tsortByColumn: {q(o['sortBy'])}")
        lignes.append("")
        lignes.append("\t\tannotation SummarizationSetBy = Automatic")
        if ty == "date":
            lignes.append("")
            lignes.append("\t\tannotation UnderlyingDateTimeDataType = Date")
        lignes.append("")
    lignes.append(f"\tpartition {q(nom)} = m")
    lignes.append("\t\tmode: import")
    lignes.append("\t\tsource =")
    lignes.append(requete_m(nom, t))
    lignes.append("")
    lignes.append("\tannotation PBI_ResultType = Table")
    lignes.append("")
    return "\n".join(lignes)


# ---------------------------------------------------------------------------
# Mesures DAX (table « Mesures »)
# ---------------------------------------------------------------------------
CLASSE_DE = 'SWITCH(TRUE(), {p} >= 0.5, "très élevé", {p} >= 0.3, "élevé", {p} >= 0.15, "modéré", {p} >= 0.05, "faible", "très faible")'

MESURES = [
    # (dossier, nom, expression, format, description)
    ("0. Repères", "Maintenant (Tunis)", "UTCNOW() + 1 / 24", "dd/mm/yyyy hh:nn",
     "Heure courante à Tunis (UTC+1)."),
    ("0. Repères", "Aujourd'hui (Tunis)", "VAR n = UTCNOW() + 1 / 24\nRETURN DATE(YEAR(n), MONTH(n), DAY(n))", "dd/mm/yyyy",
     "Date du jour à Tunis."),
    ("0. Repères", "Dernière date disponible", "CALCULATE(MAX(JourZone[date_jour]), REMOVEFILTERS())", "dd/mm/yyyy",
     "Dernier jour couvert par la météo (prévision comprise)."),
    ("0. Repères", "Jour courant", "CALCULATE(MAX(Reference[date_ref]), REMOVEFILTERS(Reference))", "dd/mm/yyyy",
     "Jour de la dernière actualisation du rapport (heure de Tunis)."),
    ("0. Repères", "Date de référence", "COALESCE(MAX(Reference[date_ref]), [Jour courant])", "dd/mm/yyyy",
     "Jour du danger affiché : celui de la dernière actualisation, sauf si un jour passé est choisi dans le sélecteur « Jour de référence »."),
    ("0. Repères", "Jour rejoué",
     "VAR courant = [Jour courant]\nVAR d = [Date de référence]\n"
     "RETURN IF(d < courant, \"Jour rejoué : \" & FORMAT(d, \"dd/mm/yyyy\") & \". Les valeurs sont celles enregistrées dans l'entrepôt pour chaque jour, et non la prévision émise ce jour-là.\")",
     None, "Avertissement affiché quand un jour passé est rejoué."),
    ("0. Repères", "Bandeau",
     "VAR r = [Jour rejoué]\nRETURN IF(ISBLANK(r), [Message état des données], r)", None,
     "Bandeau du haut de page : état des données, ou avertissement de jour rejoué."),
    ("0. Repères", "Couleur bandeau", "IF(ISBLANK([Jour rejoué]), [Couleur état des données], \"#5A6B7B\")", None,
     "Couleur du bandeau : état des données, ou gris quand un jour passé est rejoué."),
    ("0. Repères", "État court (accueil)",
     "VAR m = MAX(Fraicheur[derniere_maj_reussie])\nRETURN IF(NOT ISBLANK([Jour rejoué]), \"Jour rejoué · \" & FORMAT([Date de référence], \"dd/mm/yyyy\"),\n"
     "    IF(ISBLANK(m), \"Données à actualiser\", \"Données \" & LOWER([État des données]) & \" · \" & FORMAT(m, \"dd/mm hh:nn\")))", None,
     "Accueil : fraîcheur des données ou jour rejoué, en quelques mots."),
    ("0. Repères", "Couleur bandeau (accueil)",
     "IF(ISBLANK([Jour rejoué]) && [État des données] = \"À jour\", \"#2B3440\", [Couleur bandeau])", None,
     "Accueil : fond neutre quand les données sont à jour, couleur d'état seulement s'il y a un retard."),

    ("1. Danger", "Probabilité de feu (réf.)",
     "VAR d = [Date de référence]\nRETURN CALCULATE(MAX(JourZone[probabilite_decision]), REMOVEFILTERS(Dates), JourZone[date_jour] = d)",
     "0%", "Probabilité de feu le jour de référence (maximum des zones filtrées)."),
    ("1. Danger", "Classe de danger (réf.)",
     "VAR p = [Probabilité de feu (réf.)]\nRETURN IF(ISBLANK(p), BLANK(), " + CLASSE_DE.format(p="p") + ")",
     None, "Classe IDF correspondant à la probabilité du jour de référence."),
    ("1. Danger", "Facteur principal (réf.)",
     "VAR d = [Date de référence]\nVAR t = CALCULATETABLE(JourZone, REMOVEFILTERS(Dates), JourZone[date_jour] = d)\n"
     "RETURN MAXX(TOPN(1, t, JourZone[probabilite_decision], DESC), JourZone[facteur_principal])",
     None, "Facteur météo qui pèse le plus sur le danger du jour."),
    ("1. Danger", "Météo (réf.)",
     "VAR d = [Date de référence]\nVAR t = CALCULATETABLE(JourZone, REMOVEFILTERS(Dates), JourZone[date_jour] = d)\n"
     "VAR r = TOPN(1, t, JourZone[probabilite_decision], DESC)\n"
     "RETURN IF(COUNTROWS(t) = 0, BLANK(),\n"
     "    FORMAT(MAXX(r, JourZone[tmax_c]), \"0\") & \" °C · humidité \" & FORMAT(MAXX(r, JourZone[humidite_min_pct]), \"0\") & \" % · vent \"\n"
     "    & FORMAT(MAXX(r, JourZone[vent_max_kmh]), \"0\") & \" km/h \" & MAXX(r, JourZone[vent_secteur]))",
     None, "Conditions météo du jour de référence."),
    ("1. Danger", "Couleur classe (réf.)",
     "SWITCH([Classe de danger (réf.)]" + "".join(f', "{k}", "{v}"' for k, v in COULEUR_CLASSE.items()) + ', "#FFFFFF")',
     None, "Couleur de fond associée à la classe de danger."),
    ("1. Danger", "Couleur texte classe (réf.)",
     'IF([Classe de danger (réf.)] IN {"élevé", "très élevé"}, "#FFFFFF", "#2B2B2B")', None,
     "Couleur de texte lisible sur la couleur de classe."),
    ("1. Danger", "Zones en danger élevé",
     "COUNTROWS(FILTER(VALUES(Zones[zone_code]), [Probabilité de feu (réf.)] >= 0.3)) + 0", "0",
     "Nombre de zones en classe élevé ou très élevé le jour de référence."),
    ("1. Danger", "Liste des zones en danger élevé",
     "CONCATENATEX(FILTER(VALUES(Zones[zone]), [Probabilité de feu (réf.)] >= 0.3), Zones[zone], \", \", Zones[zone], ASC)",
     None, "Zones en danger élevé ou très élevé le jour de référence."),
    ("1. Danger", "Probabilité max (réf.)",
     "CALCULATE([Probabilité de feu (réf.)], REMOVEFILTERS(Zones))", "0%",
     "Probabilité la plus forte parmi les six zones le jour de référence."),
    ("1. Danger", "Probabilité (J-7 à J+7)",
     "VAR d = MAX(Dates[date_jour])\nVAR r = [Date de référence]\n"
     "RETURN IF(HASONEVALUE(Dates[date_jour]) && d >= r - 7 && d <= r + 7, MAX(JourZone[probabilite_decision]))",
     "0%", "Probabilité de feu sur la semaine écoulée et les jours de prévision."),
    ("1. Danger", "Probabilité (prévision)",
     "VAR d = MAX(Dates[date_jour])\nVAR r = [Date de référence]\nRETURN IF(HASONEVALUE(Dates[date_jour]) && d >= r && d <= r + 7, MAX(JourZone[probabilite_decision]))",
     "0%", "Probabilité de feu à partir du jour de référence."),
    ("1. Danger", "Couleur probabilité (prévision)",
     "VAR p = [Probabilité (prévision)]\nRETURN IF(ISBLANK(p), BLANK(), SWITCH(" + CLASSE_DE.format(p="p")
     + "".join(f', "{k}", "{v}"' for k, v in COULEUR_CLASSE.items()) + "))",
     None, "Couleur de la cellule dans la grille de prévision."),
    ("1. Danger", "Couleur texte probabilité (prévision)",
     'IF([Probabilité (prévision)] >= 0.3, "#FFFFFF", "#2B2B2B")', None, "Texte lisible sur la grille."),
    ("1. Danger", "Jours-zone en danger élevé",
     "CALCULATE(COUNTROWS(JourZone), JourZone[probabilite_decision] >= 0.3) + 0", "#,0",
     "Nombre de couples jour × zone classés élevé ou très élevé."),
    ("2. Feux", "Détections de feu", "COUNTROWS(Detections)", "#,0", "Détections satellite retenues (VIIRS)."),
    ("2. Feux", "Puissance radiative totale (MW)", "SUM(Detections[frp_mw])", "#,0", "Somme de la FRP des détections."),
    ("2. Feux", "Part confiance élevée", "DIVIDE(SUM(Detections[est_confiance_elevee]), COUNTROWS(Detections))", "0%",
     "Part des détections de confiance élevée."),
    ("2. Feux", "Jours-zone avec feu", "CALCULATE(COUNTROWS(JourZone), JourZone[jour_avec_feu] = TRUE()) + 0", "#,0",
     "Nombre de couples jour × zone ayant au moins une détection."),
    ("0. Repères", "Instant de référence",
     "VAR d = [Date de référence]\nRETURN IF(d < [Jour courant], d + 1, [Maintenant (Tunis)])", "dd/mm/yyyy hh:nn",
     "Maintenant, ou la fin du jour de référence quand un jour passé est rejoué."),
    ("2. Feux", "Détections (24 h)",
     "VAR n = [Instant de référence]\nRETURN CALCULATE(COUNTROWS(Detections), REMOVEFILTERS(Dates), Detections[observation_utc] >= n - 1, Detections[observation_utc] < n) + 0",
     "0", "Détections des dernières 24 heures (ou du jour rejoué)."),
    ("2. Feux", "Détections (7 j)",
     "VAR n = [Instant de référence]\nRETURN CALCULATE(COUNTROWS(Detections), REMOVEFILTERS(Dates), Detections[observation_utc] >= n - 7, Detections[observation_utc] < n) + 0",
     "0", "Détections des 7 derniers jours (ou des 7 jours finissant le jour rejoué)."),
    ("2. Feux", "Dernière détection",
     "CALCULATE(MAX(Detections[observation_utc]), REMOVEFILTERS(Dates))", "dd/mm/yyyy hh:nn",
     "Heure (Tunis) de la détection la plus récente."),
    ("2. Feux", "Détections depuis le 1er janvier",
     "VAR d = [Aujourd'hui (Tunis)]\nRETURN CALCULATE([Détections de feu], REMOVEFILTERS(Dates), Dates[date_jour] >= DATE(YEAR(d), 1, 1), Dates[date_jour] <= d) + 0",
     "#,0", "Détections de l'année en cours jusqu'à aujourd'hui."),
    ("2. Feux", "Détections même période N-1",
     "VAR d = EDATE([Aujourd'hui (Tunis)], -12)\nRETURN CALCULATE([Détections de feu], REMOVEFILTERS(Dates), Dates[date_jour] >= DATE(YEAR(d), 1, 1), Dates[date_jour] <= d) + 0",
     "#,0", "Détections de l'année précédente, du 1er janvier à la même date."),
    ("2. Feux", "Évolution vs N-1",
     "DIVIDE([Détections depuis le 1er janvier] - [Détections même période N-1], [Détections même période N-1])", "+0%;-0%;0%",
     "Écart relatif avec la même période de l'année précédente."),
    ("2. Feux", "Comparaison N-1 (texte)",
     "VAR a = YEAR([Aujourd'hui (Tunis)]) - 1\nVAR e = [Évolution vs N-1]\n"
     "RETURN IF(ISBLANK(e), \"Pas de comparaison possible avec \" & a,\n"
     "    FORMAT(e, \"+0%;-0%;0%\") & \" par rapport à \" & a & \" (\" & FORMAT([Détections même période N-1], \"#,0\") & \" à la même date)\")",
     None, "Phrase de comparaison avec l'année précédente."),

    ("3. Décision", "Heures depuis la mise à jour",
     "VAR m = MAX(Fraicheur[derniere_maj_reussie])\nRETURN IF(ISBLANK(m), BLANK(), DATEDIFF(m, [Maintenant (Tunis)], MINUTE) / 60)",
     "0.0", "Heures écoulées depuis le dernier chargement réussi."),
    ("3. Décision", "État des données",
     "VAR h = [Heures depuis la mise à jour]\nVAR couvre = [Dernière date disponible] >= [Aujourd'hui (Tunis)]\n"
     "RETURN SWITCH(TRUE(), ISBLANK(h), \"Inconnu\", h <= 12 && couvre, \"À jour\", h <= 48, \"En retard\", \"Périmées\")",
     None, "À jour (≤ 12 h, soit deux passages attendus, et prévision couvrant aujourd'hui), En retard (≤ 48 h), Périmées."),
    ("3. Décision", "Couleur état des données",
     'SWITCH([État des données], "À jour", "#2E7D5B", "En retard", "#9A6700", "#A62B1F")', None,
     "Couleur du bandeau d'état."),
    ("3. Décision", "Message état des données",
     "VAR m = MAX(Fraicheur[derniere_maj_reussie])\nVAR h = [Heures depuis la mise à jour]\nVAR e = [État des données]\n"
     "VAR quand = FORMAT(m, \"dd/mm/yyyy\") & \" à \" & FORMAT(m, \"hh:nn\") & \" (il y a \" & FORMAT(h, \"0\") & \" h)\"\n"
     "RETURN SWITCH(e,\n"
     "    \"À jour\", \"Données à jour : dernière mise à jour le \" & quand & \".\",\n"
     "    \"En retard\", \"Données en retard : dernière mise à jour le \" & quand & \". Le danger affiché est celui du \" & FORMAT([Date de référence], \"dd/mm/yyyy\") & \".\",\n"
     "    \"Périmées\", \"Données périmées : dernière mise à jour le \" & quand & \". Ne pas décider sur cette base sans vérifier la chaîne de collecte.\",\n"
     "    \"État des données inconnu : actualiser le modèle.\")",
     None, "Bandeau d'état affiché en haut des pages."),
    ("3. Décision", "Seuil d'alerte", "SELECTEDVALUE(Seuil[seuil], 0.3)", "0%",
     "Probabilité à partir de laquelle on mobilise : égale au rapport entre le coût d'une mobilisation et la perte évitée."),
    ("3. Décision", "Zones à mobiliser",
     "VAR s = [Seuil d'alerte]\nRETURN COUNTROWS(FILTER(VALUES(Zones[zone_code]), [Probabilité de feu (réf.)] >= s)) + 0", "0",
     "Nombre de zones dont la probabilité atteint le seuil d'alerte le jour de référence."),
    ("3. Décision", "Liste des zones à mobiliser",
     "VAR s = [Seuil d'alerte]\nRETURN CONCATENATEX(FILTER(VALUES(Zones[zone_code]), [Probabilité de feu (réf.)] >= s), Zones[zone_code], \", \", Zones[zone_code], ASC)",
     None, "Codes des zones au-dessus du seuil d'alerte le jour de référence."),
    ("3. Décision", "Zone la plus exposée",
     "MAXX(TOPN(1, ALL(Zones[zone]), [Probabilité de feu (réf.)], DESC), Zones[zone])", None,
     "Zone dont la probabilité est la plus forte le jour de référence."),
    ("3. Décision", "Décision du jour",
     "VAR d = [Date de référence]\nVAR n = [Zones à mobiliser]\nVAR s = FORMAT([Seuil d'alerte], \"0%\")\n"
     "RETURN IF(n > 0,\n"
     "    \"MOBILISATION RECOMMANDÉE le \" & FORMAT(d, \"dd/mm\") & \" : \" & n & IF(n > 1, \" zones atteignent\", \" zone atteint\") & \" le seuil d'alerte de \" & s & \" (\" & [Liste des zones à mobiliser] & \").\",\n"
     "    \"Pas d'alerte le \" & FORMAT(d, \"dd/mm\") & \" : aucune zone n'atteint le seuil d'alerte de \" & s & \". Probabilité la plus forte : \" & FORMAT([Probabilité max (réf.)], \"0%\") & \" (\" & [Zone la plus exposée] & \").\")",
     None, "Recommandation du jour pour le décideur."),
    ("3. Décision", "Risque maximal (texte)",
     "IF(ISBLANK([Probabilité max (réf.)]), \"–\", FORMAT([Probabilité max (réf.)], \"0%\"))", None, "Grand chiffre de l'accueil."),
    ("3. Décision", "Zone du risque maximal (texte)",
     "VAR c = [Zone la plus exposée]\nRETURN \"Risque de feu maximal · \" & CALCULATE(MAX(Zones[nom]), ALL(Zones), Zones[zone] = c)", None,
     "Légende du grand chiffre de l'accueil."),
    ("3. Décision", "Couleur décision",
     "[Couleur zones à mobiliser]", None, "Rouge si mobilisation recommandée, vert sinon, gris si les données sont périmées."),
    ("3. Décision", "Lecture du seuil",
     "VAR s = FORMAT([Seuil d'alerte], \"0%\")\nRETURN \"Mobiliser dès \" & s & \" de probabilité : adapté si mobiliser coûte \" & s & \" de la perte d'un feu non anticipé.\"",
     None, "Explication du seuil d'alerte (règle coût / perte)."),
    ("3. Décision", "Normale saisonnière (réf.)",
     "VAR d = [Date de référence]\nRETURN CALCULATE(MAX(JourZone[probabilite_climatologie]), REMOVEFILTERS(Dates), JourZone[date_jour] = d)",
     "0%", "Fréquence habituelle de feu dans la zone ce mois-ci (2024-2025)."),
    ("3. Décision", "Rapport à la normale (réf.)",
     "DIVIDE([Probabilité de feu (réf.)], [Normale saisonnière (réf.)])", "0.0\" ×\"",
     "Probabilité du jour rapportée à la normale du mois."),
    ("3. Décision", "Alerte sur la période", "CALCULATE([Jours-zone à mobiliser (7 j)], REMOVEFILTERS(Zones), REMOVEFILTERS(Dates)) > 0", None,
     "Vrai si au moins une zone atteint le seuil entre le jour de référence et J+7."),
    ("3. Décision", "Plan sans alerte (texte)",
     "VAR d = [Date de référence]\nVAR t = CALCULATETABLE(JourZone, REMOVEFILTERS(Dates), JourZone[date_jour] >= d, JourZone[date_jour] <= d + 7)\n"
     "VAR m = TOPN(1, t, JourZone[probabilite_decision], DESC)\n"
     "RETURN IF([Alerte sur la période], \"\", \"Aucune mobilisation : aucune zone n'atteint le seuil de \" & FORMAT([Seuil d'alerte], \"0%\") & \" du \" & FORMAT(d, \"dd/mm\") & \" au \" & FORMAT(d + 7, \"dd/mm\")\n"
     "    & \". Probabilité la plus forte : \" & FORMAT(MAXX(m, JourZone[probabilite_decision]), \"0%\") & \" (\" & MAXX(m, JourZone[zone_code]) & \", le \" & FORMAT(MAXX(m, JourZone[date_jour]), \"dd/mm\") & \").\")",
     None, "Phrase unique affichée à la place du plan quand aucune zone n'est en alerte."),
    ("3. Décision", "Action (prévision)",
     "VAR p = [Probabilité (prévision)]\nRETURN IF(ISBLANK(p), BLANK(), IF([Alerte sur la période], IF(p >= [Seuil d'alerte], \"Mobiliser\", \"–\")))",
     None, "Action recommandée pour la zone et le jour, selon le seuil d'alerte."),
    ("3. Décision", "Couleur action", 'IF([Action (prévision)] = "Mobiliser", "#A62B1F", "#FFFFFF")', None, "Fond de la cellule du plan."),
    ("3. Décision", "Couleur texte action", 'IF([Action (prévision)] = "Mobiliser", "#FFFFFF", "#5A6B5A")', None, "Texte de la cellule du plan."),
    ("3. Décision", "Jours-zone à mobiliser (7 j)",
     "VAR d = [Date de référence]\nVAR s = [Seuil d'alerte]\n"
     "RETURN COUNTROWS(FILTER(CALCULATETABLE(JourZone, REMOVEFILTERS(Dates)), JourZone[date_jour] >= d && JourZone[date_jour] <= d + 7 && JourZone[probabilite_decision] >= s)) + 0",
     "0", "Nombre de couples zone x jour au-dessus du seuil, du jour de référence à J+7."),

    ("6. Fiabilité", "Prévisions vérifiées", "SUM(FiabiliteEcheance[nb_previsions])", "#,0",
     "Prévisions de 2026 reconstituées a posteriori, de J+1 à J+7, confrontées aux observations."),
    ("6. Fiabilité", "AUC (vérification)",
     "DIVIDE(SUMX(FiabiliteEcheance, FiabiliteEcheance[auc] * FiabiliteEcheance[nb_previsions]), SUM(FiabiliteEcheance[nb_previsions]))", "0.000",
     "Pouvoir de discrimination de l'indice (1 = parfait, 0,5 = hasard)."),
    ("6. Fiabilité", "Brier de l'indice",
     "DIVIDE(SUMX(FiabiliteEcheance, FiabiliteEcheance[brier] * FiabiliteEcheance[nb_previsions]), SUM(FiabiliteEcheance[nb_previsions]))", "0.000",
     "Erreur quadratique moyenne de la probabilité annoncée."),
    ("6. Fiabilité", "Brier de la climatologie",
     "DIVIDE(SUMX(FiabiliteEcheance, FiabiliteEcheance[brier_climatologie] * FiabiliteEcheance[nb_previsions]), SUM(FiabiliteEcheance[nb_previsions]))", "0.000",
     "Erreur de la référence : fréquence habituelle par zone et par mois."),
    ("6. Fiabilité", "Gain sur la climatologie", "IF(NOT ISBLANK([Brier de la climatologie]), 1 - DIVIDE([Brier de l'indice], [Brier de la climatologie]))", "0.0%",
     "Part de l'erreur de la climatologie que l'indice supprime."),
    ("6. Fiabilité", "Biais (vérification)",
     "DIVIDE(SUMX(FiabiliteEcheance, FiabiliteEcheance[biais] * FiabiliteEcheance[nb_previsions]), SUM(FiabiliteEcheance[nb_previsions]))", "+0.0%;-0.0%;0.0%",
     "Probabilité annoncée moins fréquence observée."),
    ("6. Fiabilité", "AUC à J+1", "CALCULATE([AUC (vérification)], FiabiliteEcheance[echeance_j] = 1)", "0.00", "AUC des prévisions faites un jour à l'avance."),
    ("6. Fiabilité", "Gain à J+1", "CALCULATE([Gain sur la climatologie], FiabiliteEcheance[echeance_j] = 1)", "0.0%",
     "Gain sur la climatologie des prévisions faites un jour à l'avance."),
    ("6. Fiabilité", "Gain à J+7", "CALCULATE([Gain sur la climatologie], FiabiliteEcheance[echeance_j] = 7)", "0.0%",
     "Gain sur la climatologie des prévisions émises sept jours avant."),
    ("6. Fiabilité", "Biais à J+1", "CALCULATE([Biais (vérification)], FiabiliteEcheance[echeance_j] = 1)", "+0.0%;-0.0%;0.0%", None),
    ("6. Fiabilité", "Probabilité annoncée (J+1)",
     "CALCULATE(DIVIDE(SUMX(FiabiliteClasse, FiabiliteClasse[probabilite_annoncee] * FiabiliteClasse[nb_previsions]), SUM(FiabiliteClasse[nb_previsions])), FiabiliteClasse[echeance_j] = 1)",
     "0%", "Probabilité moyenne annoncée dans la classe (prévisions à J+1)."),
    ("6. Fiabilité", "Fréquence observée (J+1)",
     "CALCULATE(DIVIDE(SUMX(FiabiliteClasse, FiabiliteClasse[frequence_observee] * FiabiliteClasse[nb_previsions]), SUM(FiabiliteClasse[nb_previsions])), FiabiliteClasse[echeance_j] = 1)",
     "0%", "Part des jours-zone de la classe où un feu a été détecté."),
    ("6. Fiabilité", "État du garde-fou",
     "VAR t = TOPN(1, GardeFou, GardeFou[date_calcul], DESC)\n"
     "RETURN IF(COUNTROWS(GardeFou) = 0, \"Garde-fou non encore calculé\",\n"
     "    MAXX(t, GardeFou[decision]) & \" : biais de \" & FORMAT(MAXX(t, GardeFou[biais]), \"+0.0%;-0.0%;0.0%\") & \" sur \" & FORMAT(MAXX(t, GardeFou[nb_previsions]), \"#,0\") & \" prévisions (\" & FORMAT(MAXX(t, GardeFou[date_calcul]), \"dd/mm/yyyy\") & \")\")",
     None, "Dernier verdict du garde-fou de recalibrage."),
    ("6. Fiabilité", "Garde-fou (verdict)",
     "IF(COUNTROWS(GardeFou) = 0, \"non encore calculé\", MAXX(TOPN(1, GardeFou, GardeFou[date_calcul], DESC), GardeFou[decision]))",
     None, "Dernier verdict du garde-fou de recalibrage."),
    ("6. Fiabilité", "Fiabilité (texte)",
     "\"Vérifié sur \" & FORMAT([Prévisions vérifiées], \"#,0\") & \" prévisions de 2026 reconstituées a posteriori : AUC de \" & FORMAT([AUC à J+1], \"0.00\") & \" à J+1, erreur réduite de \" & FORMAT([Gain à J+1], \"0.0%\") & \" face à la climatologie (\" & FORMAT([Gain à J+7], \"0.0%\") & \" à J+7). Le jour même (J+0) n'est pas évalué.\"",
     None, "Phrase de synthèse sur la fiabilité de l'indice."),
    ("6. Fiabilité", "Résultats en direct (texte)",
     "VAR n = SUM(FiabiliteDirect[nb_previsions])\nVAR f = SUM(FiabiliteDirect[nb_jours_feu])\n"
     "VAR jours = DATEDIFF(MIN(FiabiliteDirect[premier_jour]), MAX(FiabiliteDirect[dernier_jour]), DAY) + 1\n"
     "VAR g = 1 - DIVIDE(SUMX(FiabiliteDirect, FiabiliteDirect[brier] * FiabiliteDirect[nb_previsions]), SUMX(FiabiliteDirect, FiabiliteDirect[brier_climatologie] * FiabiliteDirect[nb_previsions]))\n"
     "RETURN IF(ISBLANK(n), \"En direct : aucune prévision arrivée à échéance.\",\n"
     "    \"En direct (J+1 à J+7), compté à part : \" & FORMAT(n, \"#,0\") & \" prévisions émises avant le jour prévu, sur \" & jours & \" jours, dont \" & f & \" avec feu. Gain de \" & FORMAT(g, \"0.0%\") & \" sur la climatologie\"\n"
     "    & IF(jours < 90 || f < 100, \" : trop peu de cas pour conclure.\", \".\"))",
     None, "Prévisions réellement émises par la chaîne, séparées des prévisions reconstituées."),

    ("7. Collecte", "Satellites actifs", "CALCULATE(COUNTROWS(Satellites), Satellites[etat] = \"actif\") + 0", "0",
     "Satellites ayant publié une détection sur la zone dans les 21 derniers jours."),
    ("7. Collecte", "Satellites (texte)",
     "CONCATENATEX(FILTER(Satellites, Satellites[etat] = \"actif\"), Satellites[satellite], \", \", Satellites[satellite], ASC)", None,
     "Nom des satellites en service."),
    ("2. Feux", "Jours avec feu", "DISTINCTCOUNT(Detections[date_jour]) + 0", "#,0",
     "Jours du calendrier avec au moins une détection, toutes zones confondues (un jour compte une seule fois)."),
    ("7. Collecte", "Jours-zone avec feu (détections)",
     "COUNTROWS(SUMMARIZE(Detections, Detections[date_jour], Detections[zone_code])) + 0", "#,0",
     "Nombre de couples jour x zone ayant au moins une détection retenue."),
    ("7. Collecte", "Jours-zone avec feu (satellite)",
     "CALCULATE([Jours-zone avec feu (détections)], REMOVEFILTERS(Dates), Dates[date_jour] <= DATE(2026, 11, 2))", "#,0",
     "Jours-zone avec feu vus par le satellite jusqu'au 02/11/2026, période où les trois satellites publient."),
    ("7. Collecte", "Détections (satellite)",
     "CALCULATE(COUNTROWS(Detections), REMOVEFILTERS(Dates), Dates[date_jour] <= DATE(2026, 11, 2))", "#,0",
     "Détections retenues jusqu'au 02/11/2026, même période que les jours-zone comparés."),
    ("7. Collecte", "Part des jours-zone vus",
     "DIVIDE([Jours-zone avec feu (satellite)], CALCULATE([Jours-zone avec feu (satellite)], REMOVEFILTERS(Satellites), REMOVEFILTERS(Detections[satellite])))",
     "0%", "Part des jours-zone avec feu que ce satellite seul aurait vus."),
    ("7. Collecte", "Détections (30 j)",
     "VAR n = [Maintenant (Tunis)]\nRETURN CALCULATE(COUNTROWS(Detections), Detections[observation_utc] >= n - 30)", "#,0",
     "Détections des trente derniers jours."),
    ("7. Collecte", "Longitude (30 j)", "IF(NOT ISBLANK([Détections (30 j)]), AVERAGE(Detections[longitude]))", "0.000", None),
    ("7. Collecte", "Latitude (30 j)", "IF(NOT ISBLANK([Détections (30 j)]), AVERAGE(Detections[latitude]))", "0.000", None),
    ("7. Collecte", "FRP (30 j)", "IF(NOT ISBLANK([Détections (30 j)]), SUM(Detections[frp_mw]))", "#,0.0", None),
    ("7. Collecte", "Passages", "SUM(Continuite[nb_passages])", "#,0", "Passages réussis de la chaîne."),
    ("7. Collecte", "Passages sur 7 jours",
     "VAR d = [Aujourd'hui (Tunis)]\nRETURN CALCULATE(SUM(Continuite[nb_passages]), Continuite[jour] >= d - 6) + 0", "#,0",
     "Passages réussis de la chaîne sur les sept derniers jours."),
    ("7. Collecte", "Intervalle max sur 7 jours (h)",
     "VAR d = [Aujourd'hui (Tunis)]\nRETURN CALCULATE(MAX(Continuite[intervalle_max_h]), Continuite[jour] >= d - 6)", "0.0",
     "Plus long intervalle entre deux passages réussis sur les sept derniers jours."),
    ("7. Collecte", "Dernier passage de la chaîne", "MAX(Continuite[dernier_passage])", "dd/mm/yyyy hh:nn",
     "Heure (Tunis) du dernier passage réussi."),

    ("4. Scénarios", "Surface cumulée (ha)", "AVERAGE(SimulationPas[surface_depuis_depart_ha])", "#,0",
     "Surface brûlée depuis le départ du feu : elle ne peut pas diminuer. Le dernier jour est la surface finale du tableau."),
    ("4. Scénarios", "Surface finale (ha)", "AVERAGE(Simulations[surface_finale_ha])", "#,0", "Surface en fin de simulation."),
    ("4. Scénarios", "Facteur de croissance", "AVERAGE(Simulations[facteur_croissance_final])", "0.0",
     "Surface finale / surface initiale."),
    ("4. Scénarios", "Distance max (km)", "AVERAGE(Simulations[distance_max_km])", "0.0", "Portée maximale du front."),
    ("4. Scénarios", "Effet de la variable (ha)", "AVERAGE(SimulationShap[shap_ha])", "+#,0;-#,0;0",
     "Contribution SHAP de la variable à la surface finale."),
    ("4. Scénarios", "Scénario le plus défavorable",
     "VAR t = TOPN(1, Simulations, Simulations[surface_finale_ha], DESC)\n"
     "RETURN IF(COUNTROWS(Simulations) = 0, BLANK(), MAXX(t, Simulations[scenario_libelle]) & \" : \" & FORMAT(MAXX(t, Simulations[surface_finale_ha]), \"#,0\") & \" ha\")",
     None, "Scénario donnant la plus grande surface."),
    ("4. Scénarios", "Écart entre scénarios",
     "VAR mx = MAX(Simulations[surface_finale_ha])\nVAR mn = MIN(Simulations[surface_finale_ha])\nRETURN DIVIDE(mx, mn)",
     "0.0\"×\"", "Rapport entre le scénario le plus et le moins défavorable."),

    ("5. Qualité", "Dernière mise à jour", "MAX(Fraicheur[derniere_maj_reussie])", "dd/mm/yyyy hh:nn",
     "Dernier chargement réussi (heure de Tunis)."),
    ("5. Qualité", "Lots en échec", "MAX(Fraicheur[nb_lots_en_echec]) + 0", "0", "Lots de chargement en échec."),
    ("5. Qualité", "Lignes lues", "SUM(Lots[lignes_lues])", "#,0", None),
    ("5. Qualité", "Lignes chargées", "SUM(Lots[lignes_chargees])", "#,0", None),
    ("5. Qualité", "Lignes rejetées", "SUM(Lots[lignes_rejetees]) + 0", "#,0", None),
    ("5. Qualité", "Taux de rejet", "DIVIDE([Lignes rejetées], [Lignes lues])", "0.00%",
     "Part des lignes lues écartées par les contrôles."),
    ("5. Qualité", "Rejets", "COUNTROWS(Rejets) + 0", "#,0", "Lignes rejetées, avec leur cause."),
    ("4. Scénarios", "Départs simulés", "DISTINCTCOUNT(Simulations[depart]) + 0", "0",
     "Nombre de départs de feu réels pour lesquels des scénarios ont été simulés."),
    ("5. Qualité", "Contrôles non conformes",
     "CALCULATE(COUNTROWS(Controles), Controles[statut] <> \"CONFORME\") + 0", "0",
     "Contrôles croisés Java / SQL en écart."),
    ("5. Qualité", "Détections brutes", "SUM(QualiteDetections[nb_detections])", "#,0", None),
    ("5. Qualité", "Détections retenues", "SUM(QualiteDetections[nb_retenues])", "#,0", None),
    ("5. Qualité", "Part retenue", "DIVIDE([Détections retenues], [Détections brutes])", "0%",
     "Part des détections brutes conservées pour l'analyse."),

    ("2. Feux", "Feux par mois (saisonnalité)", "COUNTROWS(Detections) + 0", "#,0",
     "Comptage par mois pour l'analyse saisonnière."),
    ("2. Feux", "Mois les plus touchés (texte)",
     "VAR t = ADDCOLUMNS(SUMMARIZE(Detections, Dates[annee]), \"@m\",\n"
     "    MAXX(TOPN(1, ADDCOLUMNS(CALCULATETABLE(SUMMARIZE(Dates, Dates[mois], Dates[nom_mois])), \"@n\", [Détections de feu]), [@n], DESC), Dates[nom_mois]))\n"
     "RETURN \"Saison de juin à octobre · mois le plus touché : \" & CONCATENATEX(FILTER(t, CALCULATE(COUNTROWS(Detections)) >= 100), [@m] & \" en \" & Dates[annee], \", \", Dates[annee], ASC)",
     None, "Mois ayant le plus de détections, année par année, calculé sur les données affichées (années d'au moins 100 détections)."),
    ("2. Feux", "FRP médiane (MW)", "MEDIAN(Detections[frp_mw])", "0.0",
     "Puissance radiative médiane par détection."),
    ("2. Feux", "Part détections nuit",
     "DIVIDE(CALCULATE(COUNTROWS(Detections), Detections[jour_nuit] = \"N\"), COUNTROWS(Detections))", "0%",
     "Part des détections faites de nuit."),
]

# ---------------------------------------------------------------------------
# Simulateur de propagation (calculé en DAX, à la volée)
#   vitesse du front : règle des 10 % du vent à 10 m (Cruz et Alexander, 2019), valable par temps sec,
#   freinée par l'humidité du combustible fin (Gould et al., 2007 ; coefficient de Burrows, 1999)
#   forme : ellipse dont l'allongement dépend du vent (méthode canadienne FBP, Forestry Canada, 1992)
# ---------------------------------------------------------------------------
SIM_METEO = ("VAR z = [Sim zone météo]\nVAR d = [Date de référence]\n"
             "VAR jour = CALCULATE(MAX(JourZone[{col}]), REMOVEFILTERS(Dates), REMOVEFILTERS(Zones), JourZone[date_jour] = d, JourZone[zone_code] = z)\n"
             "RETURN IF(SELECTEDVALUE(SourceMeteo[mode], \"Météo du jour\") = \"Réglage manuel\", SELECTEDVALUE({param}, {defaut}), jour)")
SIM_ELLIPSE = ("VAR h = [Sim vitesse du front (km/h)]\nVAR bk = [Sim vitesse arrière (km/h)]\nVAR lb = [Sim allongement]\n"
               "VAR a1 = (h + bk) / 2\nVAR b1 = DIVIDE(a1, lb)\nVAR c1 = (h - bk) / 2\n")
SIM_POINT = (SIM_ELLIPSE + "VAR ty = SELECTEDVALUE(Front[type])\nVAR t = SELECTEDVALUE(Front[echeance_h])\n"
             "VAR th = RADIANS(SELECTEDVALUE(Front[angle_deg]))\nVAR az = RADIANS([Sim cap (°)])\n"
             "VAR xp = t * (c1 + a1 * COS(th))\nVAR yp = t * b1 * SIN(th)\n")
SIM_LOCALITE = (SIM_ELLIPSE + "VAR la0 = [Sim latitude départ]\nVAR lo0 = [Sim longitude départ]\n"
                "VAR la = SELECTEDVALUE(Localites[latitude])\nVAR lo = SELECTEDVALUE(Localites[longitude])\n"
                "VAR est = (lo - lo0) * 111.32 * COS(RADIANS(la0))\nVAR nord = (la - la0) * 111.32\n"
                "VAR az = RADIANS([Sim cap (°)])\nVAR xp = est * SIN(az) + nord * COS(az)\nVAR yp = est * COS(az) - nord * SIN(az)\n"
                "VAR qa = DIVIDE(c1 * c1, a1 * a1) - 1\nVAR qb = DIVIDE(-2 * xp * c1, a1 * a1)\n"
                "VAR qc = DIVIDE(xp * xp, a1 * a1) + DIVIDE(yp * yp, b1 * b1)\n"
                "VAR t = DIVIDE(-qb - SQRT(qb * qb - 4 * qa * qc), 2 * qa)\nVAR dist = SQRT(est * est + nord * nord)\n"
                "VAR atteint = NOT ISBLANK(la) && h > 0 && dist >= 1 && t <= 24\n")
SIM_ECHEANCE = (SIM_ELLIPSE + "VAR t = SELECTEDVALUE(Front[echeance_h])\nVAR ok = SELECTEDVALUE(Front[type]) = \"contour\" && NOT ISBLANK(h)\n")
VERS = ('SWITCH({d}, 0, "vers le nord", 45, "vers le nord-est", 90, "vers l\'est", 135, "vers le sud-est", '
        '180, "vers le sud", 225, "vers le sud-ouest", 270, "vers l\'ouest", 315, "vers le nord-ouest")')
VENANT = ('SWITCH({d}, 0, "du nord", 45, "du nord-est", 90, "de l\'est", 135, "du sud-est", '
          '180, "du sud", 225, "du sud-ouest", 270, "de l\'ouest", 315, "du nord-ouest")')
F8 = "8. Simulateur"
# Sous 20 km/h ou au-dessus de 7,5 % d'eau, le simulateur ne dessine rien : voir aussi recherche/comparer_simulateur.py (30 feux réels par vent
# faible, surface surestimée d'un facteur médian de 52).
# Domaine de validité : « works best when fine dead fuel moisture content is low (less than 7.5%) ; its use under moister conditions
# will result in an over-prediction bias » (Alexander et Cruz, Wildland Fire Canada 2019, diapositive 14). Comparaison aux feux réels faite
# avec des vents de 30 à 100 km/h ; fortes surestimations signalées sous 20 km/h (Cruz et Alexander, Wildfire Magazine, évaluation de 2020).
HUMIDITE_COMBUSTIBLE_MAX, VENT_SURESTIME = 7.5, 20
MESURES += [
    (F8, "Sim lieu de départ", f'SELECTEDVALUE(Departs[libelle], "{DEPART_SIM_DEFAUT}")', None, "Lieu de départ du feu simulé."),
    (F8, "Sim latitude départ", "VAR v = SELECTEDVALUE(Departs[latitude])\nRETURN IF(ISBLANK(v), "
     + str(dict((n, la) for n, la, lo in LOCALITES)[DEPART_SIM_DEFAUT]) + ", v)", "0.000", "Latitude du départ de feu simulé."),
    (F8, "Sim longitude départ", "VAR v = SELECTEDVALUE(Departs[longitude])\nRETURN IF(ISBLANK(v), "
     + str(dict((n, lo) for n, la, lo in LOCALITES)[DEPART_SIM_DEFAUT]) + ", v)", "0.000", "Longitude du départ de feu simulé."),
    (F8, "Sim zone météo",
     "VAR la = [Sim latitude départ]\nVAR lo = [Sim longitude départ]\n"
     "RETURN MAXX(TOPN(1, ALL(Zones), (Zones[latitude_meteo] - la) ^ 2 + ((Zones[longitude_meteo] - lo) * 0.8) ^ 2, ASC), Zones[zone_code])",
     None, "Zone dont le point de prévision météo est le plus proche du départ."),
    (F8, "Sim vent (km/h)", SIM_METEO.format(col="vent_max_kmh", param="Vent[vent_kmh]", defaut=30), "0",
     "Vent à 10 m utilisé : vent maximal du jour dans la zone, ou réglage manuel."),
    (F8, "Sim humidité (%)", SIM_METEO.format(col="humidite_min_pct", param="Humidite[humidite_pct]", defaut=30), "0",
     "Humidité de l'air utilisée : minimum du jour dans la zone, ou réglage manuel."),
    (F8, "Sim température (°C)", SIM_METEO.format(col="tmax_c", param="Temperature[temperature_c]", defaut=30), "0",
     "Température utilisée : maximum du jour dans la zone, ou réglage manuel."),
    (F8, "Sim direction du vent (°)",
     "VAR z = [Sim zone météo]\nVAR d = [Date de référence]\n"
     "VAR s = CALCULATE(MAX(JourZone[vent_secteur]), REMOVEFILTERS(Dates), REMOVEFILTERS(Zones), JourZone[date_jour] = d, JourZone[zone_code] = z)\n"
     "VAR jour = SWITCH(s, \"N\", 0, \"NE\", 45, \"E\", 90, \"SE\", 135, \"S\", 180, \"SO\", 225, \"O\", 270, \"NO\", 315)\n"
     "RETURN IF(SELECTEDVALUE(SourceMeteo[mode], \"Météo du jour\") = \"Réglage manuel\", SELECTEDVALUE(DirectionVent[degres], 315), jour)",
     "0", "Direction d'où vient le vent, en degrés (0 = nord)."),
    (F8, "Sim cap (°)", "VAR d = [Sim direction du vent (°)]\nRETURN IF(NOT ISBLANK(d), MOD(d + 180, 360))", "0",
     "Direction vers laquelle le feu avance : à l'opposé de celle d'où vient le vent."),
    (F8, "Sim humidité du combustible (%)",
     "VAR hr = [Sim humidité (%)]\nVAR t = [Sim température (°C)]\nRETURN IF(NOT ISBLANK(hr) && NOT ISBLANK(t), 2.76 + 0.124 * hr - 0.0187 * t)",
     "0.0", "Teneur en eau du combustible mort fin, estimée à partir de l'humidité de l'air et de la température (Gould et al., 2007)."),
    (F8, "Sim frein de l'humidité",
     "VAR m = [Sim humidité du combustible (%)]\nRETURN IF(NOT ISBLANK(m), MIN(1, 18.35 * POWER(m, -1.495)))", "0.00",
     "Coefficient entre 0 et 1 : 1 par temps sec (combustible à 7 % d'eau ou moins), plus petit quand l'air est humide."),
    (F8, "Sim vitesse du front (km/h)",
     "VAR u = [Sim vent (km/h)]\nVAR f = [Sim frein de l'humidité]\nRETURN IF(NOT ISBLANK(u) && NOT ISBLANK(f) && NOT [Sim hors domaine], 0.1 * u * f)", "0.0",
     "Vitesse d'avancée de la tête du feu : 10 % du vent à 10 m (Cruz et Alexander, 2019), freinée par l'humidité. Vide hors du domaine de validité."),
    (F8, "Sim hors domaine",
     f"VAR m = [Sim humidité du combustible (%)]\nRETURN NOT ISBLANK(m) && (m >= {HUMIDITE_COMBUSTIBLE_MAX} || [Sim vent (km/h)] < {VENT_SURESTIME})", None,
     "Vrai si le combustible fin atteint 7,5 % d'eau ou si le vent est sous 20 km/h : les auteurs de la règle des 10 % y annoncent une surestimation."),
    (F8, "Sim mode manuel", 'SELECTEDVALUE(SourceMeteo[mode], "Météo du jour") = "Réglage manuel"', None, "Vrai si les réglages manuels sont utilisés."),
    (F8, "Sim titre vent", 'IF([Sim mode manuel], "Vent (km/h)", "Vent inutilisé")', None, "Titre du réglage du vent."),
    (F8, "Sim titre direction", 'IF([Sim mode manuel], "Vent venant du", "Direction inutilisée")', None, "Titre du réglage de la direction."),
    (F8, "Sim titre humidité", 'IF([Sim mode manuel], "Humidité (%)", "Hum. inutilisée")', None, "Titre du réglage de l'humidité."),
    (F8, "Sim titre température", 'IF([Sim mode manuel], "Température (°C)", "Temp. inutilisée")', None, "Titre du réglage de la température."),
    (F8, "Sim titre jour", 'IF([Sim mode manuel], "Jour inutilisé", "Jour de référence")', None, "Titre du choix du jour."),
    (F8, "Sim fond réglages", 'IF([Sim mode manuel], "#FFFFFF", "#DDD8D1")', None, "Fond des réglages manuels : gris quand ils ne servent pas."),
    (F8, "Sim texte réglages", 'IF([Sim mode manuel], "#2B2B2B", "#5A5A5A")', None, "Couleur du titre des réglages manuels."),
    (F8, "Sim fond jour", 'IF([Sim mode manuel], "#DDD8D1", "#FFFFFF")', None, "Fond du choix du jour : gris en réglage manuel."),
    (F8, "Sim vitesse (texte)", 'VAR v = [Sim vitesse du front (km/h)]\nRETURN IF(ISBLANK(v), "–", FORMAT(v, "0.0"))', None, "Vitesse affichée, tiret si aucun calcul valable."),
    (F8, "Sim distance en 6 h (texte)", 'VAR v = [Sim distance en 6 h (km)]\nRETURN IF(ISBLANK(v), "–", FORMAT(v, "0.0"))', None, "Distance affichée, tiret si aucun calcul valable."),
    (F8, "Sim surface en 6 h (texte)", 'VAR v = [Sim surface en 6 h (ha)]\nRETURN IF(ISBLANK(v), "–", FORMAT(v, "#,0"))', None, "Surface affichée, tiret si aucun calcul valable."),
    (F8, "Sim allongement",
     "VAR u = [Sim vent (km/h)]\nRETURN IF(NOT ISBLANK(u), 1 + 8.729 * POWER(1 - EXP(-0.03 * u), 2.155))", "0.0",
     "Rapport longueur / largeur de l'ellipse de feu selon le vent (méthode canadienne FBP)."),
    (F8, "Sim vitesse arrière (km/h)",
     "VAR lb = [Sim allongement]\nVAR e = SQRT(1 - DIVIDE(1, lb * lb))\nRETURN IF(NOT ISBLANK(lb), [Sim vitesse du front (km/h)] * DIVIDE(1 - e, 1 + e))",
     "0.00", "Vitesse du feu contre le vent, déduite de la forme de l'ellipse."),
    (F8, "Sim point est (km)",
     SIM_POINT + "RETURN SWITCH(ty, \"depart\", 0, \"contour\", IF(NOT ISBLANK(h), xp * SIN(az) + yp * COS(az)))", "0.0",
     "Position du point du contour, en km vers l'est depuis le départ."),
    (F8, "Sim point nord (km)",
     SIM_POINT + "RETURN SWITCH(ty, \"depart\", 0, \"contour\", IF(NOT ISBLANK(h), xp * COS(az) - yp * SIN(az)))",
     "0.0", "Position du point du contour, en km vers le nord depuis le départ."),
    (F8, "Sim point latitude",
     "VAR n = [Sim point nord (km)]\nRETURN IF(NOT ISBLANK(n), [Sim latitude départ] + n / 111.32)",
     "0.0000", "Latitude du point du contour."),
    (F8, "Sim point longitude",
     "VAR e = [Sim point est (km)]\nVAR la0 = [Sim latitude départ]\n"
     "RETURN IF(NOT ISBLANK(e), [Sim longitude départ] + e / (111.32 * COS(RADIANS(la0))))",
     "0.0000", "Longitude du point du contour."),
    (F8, "Sim plan est",
     "VAR e = [Sim point est (km)]\nVAR h = [Sim vitesse du front (km/h)]\nVAR c1 = (h - [Sim vitesse arrière (km/h)]) / 2\n"
     "RETURN IF(NOT ISBLANK(e), DIVIDE(e - 12 * c1 * SIN(RADIANS([Sim cap (°)])), 12 * h))", "0.00",
     "Abscisse du point dans le plan du front : distance vers l'est rapportée à l'avancée en 12 h, centrée sur l'ellipse de 12 h."),
    (F8, "Sim plan nord",
     "VAR n = [Sim point nord (km)]\nVAR h = [Sim vitesse du front (km/h)]\nVAR c1 = (h - [Sim vitesse arrière (km/h)]) / 2\n"
     "RETURN IF(NOT ISBLANK(n), DIVIDE(n - 12 * c1 * COS(RADIANS([Sim cap (°)])), 12 * h))", "0.00",
     "Ordonnée du point dans le plan du front."),
    (F8, "Sim titre du plan",
     "VAR h = [Sim vitesse du front (km/h)]\nRETURN IF(ISBLANK(h), \"Forme du front\", \"Forme du front (\" & FORMAT(h * 12, \"0\") & \" km en 12 h)\")",
     None, "Titre du plan du front, avec l'échelle."),
    (F8, "Sim distance parcourue (km)", SIM_ECHEANCE + "RETURN IF(ok, h * t)", "0.0", "Distance parcourue par la tête du feu à l'échéance."),
    (F8, "Sim largeur (km)", SIM_ECHEANCE + "RETURN IF(ok, 2 * b1 * t)", "0.0", "Plus grande largeur de la zone brûlée à l'échéance."),
    (F8, "Sim surface (ha)", SIM_ECHEANCE + "RETURN IF(ok, PI() * a1 * b1 * t * t * 100)", "#,0", "Surface de l'ellipse à l'échéance."),
    (F8, "Sim périmètre (km)",
     SIM_ECHEANCE + "VAR a = a1 * t\nVAR b = b1 * t\nRETURN IF(ok, PI() * (3 * (a + b) - SQRT((3 * a + b) * (a + 3 * b))))", "0.0",
     "Longueur du contour du feu à l'échéance (formule de Ramanujan)."),
    (F8, "Sim distance en 6 h (km)", "[Sim vitesse du front (km/h)] * 6", "0.0", "Distance parcourue par la tête du feu en six heures."),
    (F8, "Sim surface en 6 h (ha)", SIM_ELLIPSE + "RETURN IF(NOT ISBLANK(h), PI() * a1 * b1 * 36 * 100)", "#,0", "Surface brûlée en six heures."),
    (F8, "Sim arrivée (h)", SIM_LOCALITE + "RETURN IF(atteint, t)", "0.0", "Heures avant que le feu atteigne la localité, si elle est atteinte en moins de 24 h."),
    (F8, "Sim arrivée",
     "VAR t = [Sim arrivée (h)]\nVAR m = ROUND(t * 60, 0)\nRETURN IF(NOT ISBLANK(t), INT(m / 60) & \" h \" & FORMAT(MOD(m, 60), \"00\"))", None,
     "Délai d'arrivée du feu, en heures et minutes."),
    (F8, "Sim distance de la localité (km)", SIM_LOCALITE + "RETURN IF(atteint, dist)", "0.0", "Distance entre le départ et la localité."),
    (F8, "Sim première localité",
     "VAR t = FILTER(ADDCOLUMNS(Localites, \"@t\", [Sim arrivée (h)]), NOT ISBLANK([@t]))\nVAR p = TOPN(1, t, [@t], ASC)\nVAR m = ROUND(MINX(p, [@t]) * 60, 0)\n"
     "RETURN IF(COUNTROWS(t) = 0, \"Aucune localité suivie n'est atteinte en 24 h.\",\n"
     "    \"Première localité atteinte : \" & MINX(p, Localites[nom]) & \", en \" & INT(m / 60) & \" h \" & FORMAT(MOD(m, 60), \"00\") & \".\")",
     None, "Première localité de la liste atteinte par le feu."),
    (F8, "Sim localités atteintes", "COUNTROWS(FILTER(Localites, NOT ISBLANK([Sim arrivée (h)]))) + 0", "0",
     "Nombre de localités suivies atteintes en moins de 24 h."),
    (F8, "Sim lecture",
     "VAR u = [Sim vent (km/h)]\nVAR v = [Sim vitesse du front (km/h)]\nVAR manuel = SELECTEDVALUE(SourceMeteo[mode], \"Météo du jour\") = \"Réglage manuel\"\n"
     "VAR source = IF(manuel, \"réglage manuel\", \"météo du \" & FORMAT([Date de référence], \"dd/mm/yyyy\") & \", zone \" & [Sim zone météo])\n"
     "VAR m = [Sim humidité du combustible (%)]\n"
     "VAR motif = IF(m >= 7.5, \"végétation trop humide (\" & FORMAT(m, \"0.0\") & \" % d'eau estimée, limite 7,5 %)\", \"\") & IF(m >= 7.5 && u < 20, \" et \", \"\") & IF(u < 20, \"vent trop faible (\" & FORMAT(u, \"0\") & \" km/h, limite 20 km/h)\", \"\")\n"
     "RETURN IF([Sim hors domaine], \"Pas de simulation : \" & motif & \". Hors de ces limites, les auteurs de la formule annoncent une forte surestimation (Alexander et Cruz, 2019 et 2020). \"\n"
     "    & \"Conditions : \" & FORMAT([Sim humidité (%)], \"0\") & \" % d'humidité, \" & FORMAT([Sim température (°C)], \"0\") & \" °C (\" & source & \"). La pluie n'est pas prise en compte.\",\n"
     "  IF(ISBLANK(v), \"Météo indisponible pour ce jour : choisir le réglage manuel.\",\n"
     "    \"Départ : \" & [Sim lieu de départ] & \". Vent de \" & FORMAT(u, \"0\") & \" km/h venant \" & " + VENANT.format(d="[Sim direction du vent (°)]")
     + " & \", humidité \" & FORMAT([Sim humidité (%)], \"0\") & \" %, \" & FORMAT([Sim température (°C)], \"0\") & \" °C (\" & source & \"). Le feu avance \" & "
     + VERS.format(d="[Sim cap (°)]") + " & \" à \" & FORMAT(v, \"0.0\") & \" km/h : en 6 h, il parcourt \" & FORMAT(v * 6, \"0\") & \" km et couvre \" & FORMAT([Sim surface en 6 h (ha)], \"#,0\") & \" ha si rien ne l'arrête. \" & [Sim première localité]"
     + " & \" Calcul théorique, non validé sur des feux tunisiens. La pluie n'est pas prise en compte.\"))",
     None, "Phrase de lecture du simulateur, ou message quand la formule n'est pas valable."),
    ("1. Danger", "Latitude de la zone", "AVERAGE(Zones[latitude_meteo])", "0.00", "Latitude du point de prévision de la zone."),
    ("1. Danger", "Longitude de la zone", "AVERAGE(Zones[longitude_meteo])", "0.00", "Longitude du point de prévision de la zone."),
    ("1. Danger", "Couleur carte (réf.)",
     "SWITCH([Classe de danger (réf.)], \"très faible\", \"#FFF4D6\", \"faible\", \"#FFD98A\", \"modéré\", \"#F9A03F\", \"élevé\", \"#D9541E\", \"très élevé\", \"#8E1F0F\", \"#FFFFFF\")",
     None, "Couleur du point de la zone sur la carte satellite (plus vive que celle du tableau, pour rester lisible sur l'image)."),
]


# ---------------------------------------------------------------------------
# Code couleur d'état : chaque chiffre à surveiller a un niveau (0 à 3), une couleur et un mot
#   détections : repères tirés de l'historique (médiane et 9e décile des jours depuis 2024)
#   gris : la dernière collecte est trop ancienne pour affirmer que tout va bien
# ---------------------------------------------------------------------------
F9 = "9. Code couleur"


def repere(jours, fonction):
    """Repère historique du nombre de détections sur une fenêtre de `jours` jours, zone filtrée comprise."""
    return ("VAR fin = [Aujourd'hui (Tunis)] - 1\nVAR historique = CALCULATETABLE(\n"
            "    ADDCOLUMNS(FILTER(VALUES(Dates[date_jour]), Dates[date_jour] >= DATE(2024, 1, 1) && Dates[date_jour] <= fin),\n"
            "        \"@n\", VAR d = Dates[date_jour] RETURN CALCULATE(COUNTROWS(Detections), REMOVEFILTERS(Dates), "
            f"Dates[date_jour] > d - {jours}, Dates[date_jour] <= d) + 0),\n"
            "    REMOVEFILTERS(Dates), REMOVEFILTERS(Detections[detection_key], Detections[observation_utc], Detections[frp_mw], Detections[confiance_niveau]))\n"
            f"RETURN {fonction}")


def niveau_detections(mesure, j):
    return (f"VAR n = [{mesure}]\nRETURN SWITCH(TRUE(), n > [Repère élevé ({j})], 3, [Collecte trop ancienne], 0, "
            f"n > [Repère habituel ({j})], 2, 1)")


ETATS = [
    # (nom, expression du niveau, mots des niveaux 0 à 3, description de la règle)
    ("détections (24 h)", niveau_detections("Détections (24 h)", "24 h"),
     ("Non vérifiable", "Habituel", "À surveiller", "Très élevé"),
     "Vert jusqu'à la médiane des jours depuis 2024, ambre jusqu'au 9e décile, rouge au-delà. Gris si la dernière collecte date de plus de 24 h."),
    ("détections (7 j)", niveau_detections("Détections (7 j)", "7 j"),
     ("Non vérifiable", "Habituel", "À surveiller", "Très élevé"),
     "Même règle que sur 24 h, appliquée aux semaines glissantes depuis 2024."),
    ("zones à mobiliser", "IF([Prévision périmée], 0, IF([Zones à mobiliser] > 0, 3, 1))",
     ("Non vérifiable", "Pas d'alerte", "Pas d'alerte", "Mobiliser"), "Rouge dès qu'une zone atteint le seuil d'alerte, vert sinon."),
    ("jours-zone à mobiliser", "IF([Prévision périmée], 0, IF([Zones à mobiliser] > 0, 3, IF([Jours-zone à mobiliser (7 j)] > 0, 2, 1)))",
     ("Non vérifiable", "Pas d'alerte", "À préparer", "Mobiliser"),
     "Rouge si une zone atteint le seuil le jour de référence, ambre si le seuil n'est atteint que dans les jours suivants, vert sinon."),
    ("satellites", "SWITCH(TRUE(), COUNTROWS(ALL(Satellites)) = 0, 0, [Satellites actifs] >= 2, 1, [Satellites actifs] = 1, 2, 3)",
     ("Inconnu", "Couverture normale", "Couverture réduite", "Aucun satellite"), "Vert avec deux satellites ou plus, ambre avec un seul, rouge sans aucun."),
    ("gain à J+1", "IF(ISBLANK([Gain à J+1]), 0, IF([Gain à J+1] > 0, 1, 3))", ("Inconnu", "Indice utile en 2026", "", "Aucun gain en 2026"), "Vert si l'indice bat la climatologie, rouge sinon."),
    ("gain à J+7", "IF(ISBLANK([Gain à J+7]), 0, IF([Gain à J+7] > 0, 1, 3))", ("Inconnu", "Indice utile en 2026", "", "Aucun gain en 2026"), "Vert si l'indice bat la climatologie, rouge sinon."),
    ("AUC", "SWITCH(TRUE(), ISBLANK([AUC à J+1]), 0, [AUC à J+1] >= 0.8, 1, [AUC à J+1] >= 0.7, 2, 3)", ("Inconnu", "Très bon", "Acceptable", "Faible"),
     "Vert à partir de 0,8, ambre à partir de 0,7, rouge en dessous."),
    ("garde-fou", "SWITCH(TRUE(), COUNTROWS(GardeFou) = 0, 0, LEFT([Garde-fou (verdict)], 22) = \"biais non significatif\", 1, 2)",
     ("Non calculé", "Rien à corriger", "Recalibrage", ""), "Vert si l'indice est jugé fiable, ambre si une correction est appliquée ou si l'historique est insuffisant."),
    ("mise à jour", "SWITCH([État des données], \"À jour\", 1, \"En retard\", 2, \"Périmées\", 3, 0)",
     ("Inconnu", "À jour", "En retard", "Périmées"), "Reprend l'état des données du bandeau."),
    ("intervalle de collecte", "SWITCH(TRUE(), ISBLANK([Intervalle max sur 7 jours (h)]), 0, [Intervalle max sur 7 jours (h)] <= 8, 1, [Intervalle max sur 7 jours (h)] <= 12, 2, 3)",
     ("Inconnu", "Comme annoncé", "Espacé", "En retard"), "Vert jusqu'à 8 h entre deux passages (6 h annoncées), ambre jusqu'à 12 h, rouge au-delà."),
    ("lots en échec", "IF(COUNTROWS(Fraicheur) = 0, 0, IF([Lots en échec] > 0, 3, 1))", ("Inconnu", "Aucun échec", "", "À corriger"), "Rouge dès qu'un lot est en échec."),
    ("contrôles", "IF(COUNTROWS(ALL(Controles)) = 0, 0, IF([Contrôles non conformes] > 0, 3, 1))", ("Inconnu", "Conforme", "", "À corriger"), "Rouge dès qu'un contrôle croisé est en écart."),
]
MESURES += [
    (F9, "Collecte trop ancienne",
     "VAR h = [Heures depuis la mise à jour]\nRETURN ISBLANK([Jour rejoué]) && (ISBLANK(h) || h > 24)", None,
     "Vrai si la dernière collecte a plus de 24 h : un faible nombre de détections ne prouve alors rien."),
    (F9, "Prévision périmée",
     "ISBLANK([Jour rejoué]) && [État des données] IN {\"Périmées\", \"Inconnu\"}", None,
     "Vrai si les données sont trop anciennes pour décider."),
    (F9, "Repère habituel (24 h)", repere(1, "MEDIANX(historique, [@n])"), "#,0", "Médiane du nombre de détections par jour depuis 2024."),
    (F9, "Repère élevé (24 h)", repere(1, "PERCENTILEX.INC(historique, [@n], 0.9)"), "#,0", "Nombre de détections que 9 jours sur 10 ne dépassent pas depuis 2024."),
    (F9, "Repère habituel (7 j)", repere(7, "MEDIANX(historique, [@n])"), "#,0", "Médiane du nombre de détections sur sept jours glissants depuis 2024."),
    (F9, "Repère élevé (7 j)", repere(7, "PERCENTILEX.INC(historique, [@n], 0.9)"), "#,0", "Nombre de détections sur sept jours que 9 semaines glissantes sur 10 ne dépassent pas."),
    (F9, "Repères (texte)",
     "\"Repères depuis 2024, pour 24 h : \" & FORMAT([Repère habituel (24 h)], \"0\") & \" en temps habituel, très élevé au-delà de \" & FORMAT([Repère élevé (24 h)], \"0\") & \" (dépassé 1 jour sur 10)\"",
     None, "Rappel des repères qui fixent la couleur du nombre de détections."),
]
for nom_e, expr_e, mots_e, regle_e in ETATS:
    MESURES += [
        (F9, f"Niveau {nom_e}", expr_e, "0", f"0 gris, 1 vert, 2 ambre, 3 rouge. {regle_e}"),
        (F9, f"Couleur {nom_e}", f"SWITCH([Niveau {nom_e}]" + "".join(f', {k}, "{v}"' for k, v in COULEUR_ETAT.items()) + ")", None, regle_e),
        (F9, f"État {nom_e}", f"SWITCH([Niveau {nom_e}]" + "".join(f', {k}, "{v}"' for k, v in enumerate(mots_e) if v) + ")", None,
         "Mot affiché à côté de la couleur, pour ne pas dépendre de la seule couleur."),
    ]


def tmdl_mesures():
    lignes = ["table Mesures", f"\tlineageTag: {tag('table', 'Mesures')}", ""]
    for dossier, nom, expr, fmt, desc in MESURES:
        if desc:
            lignes.append(f"\t/// {desc}")
        if "\n" in expr:
            lignes.append(f"\tmeasure {q(nom)} = ```")
            for l in expr.split("\n"):
                lignes.append("\t\t\t" + l)
            lignes.append("\t\t\t```")
        else:
            lignes.append(f"\tmeasure {q(nom)} = {expr}")
        if fmt:
            lignes.append(f"\t\tformatString: {fmt}")
        lignes.append(f"\t\tdisplayFolder: {dossier}")
        lignes.append(f"\t\tlineageTag: {tag('measure', nom)}")
        lignes.append("")
    lignes += ["\tcolumn Colonne", "\t\tdataType: string", "\t\tisHidden",
               f"\t\tlineageTag: {tag('col', 'Mesures', 'Colonne')}", "\t\tsummarizeBy: none",
               "\t\tsourceColumn: Colonne", "", "\t\tannotation SummarizationSetBy = Automatic", "",
               "\tpartition Mesures = m", "\t\tmode: import", "\t\tsource =",
               '\t\t\t\tlet\n\t\t\t\t    Source = #table(type table [Colonne = text], {})\n\t\t\t\tin\n\t\t\t\t    Source',
               "", "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(lignes)


def generer_modele():
    # On garde le cache local de Power BI Desktop (.pbi) : sans lui, chaque régénération impose une actualisation complète
    cache, garde = MODELE / ".pbi", SORTIE / "_cache_pbi"
    if cache.exists():
        if garde.exists():
            shutil.rmtree(garde)
        shutil.move(str(cache), str(garde))
    if MODELE.exists():
        shutil.rmtree(MODELE)
    if garde.exists():
        MODELE.mkdir(parents=True)
        shutil.move(str(garde), str(cache))
    d = MODELE / "definition"
    ecrire(MODELE / "definition.pbism", {
        "$schema": f"{SCHEMA}/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.0", "settings": {}})
    # Disposition de la vue de modèle : un onglet « Constellation » (faits et dimensions) et l'onglet de toutes les tables
    def noeud(nom, x, y, h=300, w=250):
        return {"location": {"x": x, "y": y}, "nodeIndex": nom, "size": {"height": h, "width": w}, "zIndex": 0}
    constellation = [noeud("Satellites", 0, 0, 300), noeud("Heures", 0, 340, 220), noeud("Detections", 300, 0, 640), noeud("Dates", 600, 0, 320),
                     noeud("Zones", 600, 350, 290), noeud("JourZone", 900, 0, 640),
                     noeud("Simulations", 1250, 0, 640), noeud("SimulationPas", 1550, 0, 320), noeud("SimulationShap", 1550, 350, 290)]
    places = {n["nodeIndex"] for n in constellation}
    autres = [t for t in list(TABLES) + ["Mesures"] if t not in places]
    toutes = list(constellation) + [noeud(t, (i % 6) * 280, 720 + (i // 6) * 240, 210) for i, t in enumerate(autres)]
    def diagramme(i, nom, noeuds):
        return {"ordinal": i, "scrollPosition": {"x": 0, "y": 0}, "nodes": noeuds, "name": nom, "zoomValue": 100,
                "pinKeyFieldsToTop": False, "showExtraHeaderInfo": False, "hideKeyFieldsWhenCollapsed": False, "tablesLocked": False}
    ecrire(MODELE / "diagramLayout.json", {"version": "1.1.0",
           "diagrams": [diagramme(0, "All tables", toutes), diagramme(1, "Constellation", constellation)],
           "selectedDiagram": "Constellation", "defaultDiagram": "All tables"})
    ecrire(MODELE / ".platform", {
        "$schema": f"{SCHEMA}/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": NOM},
        "config": {"version": "2.0", "logicalId": tag("logical", "modele")}})
    ecrire(d / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n\n")
    noms = list(TABLES) + ["Mesures"]
    model = [
        "model Model", "\tculture: fr-FR", "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tdiscourageImplicitMeasures", "\tsourceQueryCulture: fr-FR", "\tdataAccessOptions",
        "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
        "queryGroup Parametres", "", "\tannotation PBI_QueryGroupOrder = 0", "",
        "annotation __PBI_TimeIntelligenceEnabled = 0", "",
        "annotation PBI_QueryOrder = " + json.dumps(["Serveur", "Base"] + noms, ensure_ascii=False), "",
    ] + [f"ref table {q(n)}" for n in noms] + [""]
    ecrire(d / "model.tmdl", "\n".join(model))
    expr = []
    for nom, val in (("Serveur", SERVEUR), ("Base", BASE)):
        expr += [f'expression {nom} = "{val}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
                 f"\tlineageTag: {tag('expr', nom)}", "\tqueryGroup: Parametres", "",
                 "\tannotation PBI_ResultType = Text", ""]
    ecrire(d / "expressions.tmdl", "\n".join(expr))
    rel = []
    for f, fc, t, tc in RELATIONS:
        rel += [f"relationship {tag('rel', f, fc, t)}", f"\tfromColumn: {q(f)}.{q(fc)}",
                f"\ttoColumn: {q(t)}.{q(tc)}", ""]
    ecrire(d / "relationships.tmdl", "\n".join(rel))
    for nom, t in TABLES.items():
        ecrire(d / "tables" / f"{nom}.tmdl", tmdl_table(nom, t))
    ecrire(d / "tables" / "Mesures.tmdl", tmdl_mesures())


# ---------------------------------------------------------------------------
# Rapport PBIR
# ---------------------------------------------------------------------------
V_VISUEL = f"{SCHEMA}/item/report/definition/visualContainer/2.7.0/schema.json"


def lit(v):
    """Valeur littérale PBIR."""
    if isinstance(v, bool):
        return {"expr": {"Literal": {"Value": "true" if v else "false"}}}
    if isinstance(v, (int, float)):
        return {"expr": {"Literal": {"Value": f"{v}D"}}}
    return {"expr": {"Literal": {"Value": "'" + str(v).replace("'", "''") + "'"}}}


def couleur(v):
    return {"solid": {"color": lit(v)}}


def couleur_mesure(m):
    return {"solid": {"color": {"expr": champ(m)}}}


def champ(ref):
    """'Table.Colonne' pour une colonne, '[Mesure]' pour une mesure."""
    if ref.startswith("["):
        return {"Measure": {"Expression": {"SourceRef": {"Entity": "Mesures"}}, "Property": ref[1:-1]}}
    t, c = ref.split(".", 1)
    return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}


def qref(ref):
    return "Mesures." + ref[1:-1] if ref.startswith("[") else ref


def projection(ref, nom=None, active=False):
    p = {"field": champ(ref), "queryRef": qref(ref), "nativeQueryRef": qref(ref).split(".", 1)[1]}
    if nom:
        p["displayName"] = nom
    if active:
        p["active"] = True
    return p


def conteneur(titre=None, fond=None, bordure=True, sous_titre=None, ombre=False):
    o = {}
    if titre:
        o["title"] = [{"properties": {"show": lit(True), "text": lit(titre), "fontSize": lit(11),
                                      "fontColor": couleur(TEXTE), "bold": lit(True),
                                      "fontFamily": lit("Segoe UI Semibold")}}]
    else:
        o["title"] = [{"properties": {"show": lit(False)}}]
    if sous_titre:
        o["subTitle"] = [{"properties": {"show": lit(True), "text": lit(sous_titre), "fontSize": lit(9),
                                         "fontColor": couleur(GRIS_DOUX),
                                         "fontFamily": lit("Segoe UI")}}]
    o["background"] = [{"properties": {"show": lit(True), "color": couleur(fond or "#FFFFFF"),
                                       "transparency": lit(0)}}]
    o["border"] = [{"properties": {"show": lit(bordure), "color": couleur("#E3DDD5"), "radius": lit(8)}}]
    o["dropShadow"] = [{"properties": {"show": lit(False)}}]      # pas d'ombre : une bordure fine suffit
    o["padding"] = [{"properties": {"top": lit(8), "bottom": lit(8), "left": lit(12), "right": lit(12)}}]
    return o


# Barre de navigation : (nom de la page, libellé du bouton, largeur du bouton)
NAVIGATION = [("accueil", "Accueil", 60), ("synthese", "Synthèse", 68), ("prevision", "Prévision", 70),
              ("temps_reel", "Surveillance", 86), ("simulateur", "Simulateur", 80), ("activite", "Activité", 62),
              ("fiabilite", "Fiabilité", 66), ("qualite", "Qualité", 62), ("methode", "Méthode", 70)]


OMBRE_DOUCE = [{"properties": {"show": lit(True), "preset": lit("Custom"), "position": lit("Outer"), "color": couleur("#1E2A36"),
                              "transparency": lit(86), "shadowBlur": lit(14), "shadowSpread": lit(1), "shadowDistance": lit(3), "angle": lit(90)}}]


class Page:
    def __init__(self, nom, titre, sous_titre):
        self.nom = nom
        self.id = ident("page", nom)
        self.titre = titre
        self.visuels = []
        self.forme("hdr_bar", 0, 0, 1280, 56, ACCENT)
        self.texte(f"{titre}", 16, 0, 560, 34, taille=16, gras=True, couleur_t="#FFFFFF")
        self.texte(sous_titre, 16, 30, 1100, 26, taille=9, couleur_t="#FFFFFFCC")
        x = 1264 - sum(l for _, _, l in NAVIGATION) - 4 * (len(NAVIGATION) - 1)
        for cible, libelle, l in NAVIGATION:
            self.bouton(f"nav_{cible}", x, 5, l, 24, cible, libelle, actif=(cible == nom))
            x += l + 4

    def bouton(self, cle, x, y, w, h, cible, libelle=None, actif=False, tuile=False):
        """Bouton de navigation vers une page. tuile=True : bouton transparent posé sur une tuile de l'accueil."""
        def etat(nom_etat, **props):
            return {"properties": props, "selector": {"id": nom_etat}}
        if tuile:
            fonds = [etat("default", fillColor=couleur("#FFFFFF"), transparency=lit(100)),
                     etat("hover", fillColor=couleur(ARDOISE), transparency=lit(88)),
                     etat("selected", fillColor=couleur(ARDOISE), transparency=lit(80))]
        elif actif:
            fonds = [etat(e, fillColor=couleur("#FFFFFF"), transparency=lit(0)) for e in ("default", "hover", "selected")]
        else:
            fonds = [etat("default", fillColor=couleur("#FFFFFF"), transparency=lit(100)),
                     etat("hover", fillColor=couleur("#FFFFFF"), transparency=lit(75)),
                     etat("selected", fillColor=couleur("#FFFFFF"), transparency=lit(60))]
        objets = {"icon": [{"properties": {"show": lit(False)}}],
                  "outline": [{"properties": {"show": lit(False)}}],
                  "fill": [{"properties": {"show": lit(True)}}] + fonds,
                  "shape": [{"properties": {"tileShape": lit("rectangleRounded"), "rectangleRoundedCurve": lit(5 if tuile else 30)},
                             "selector": {"id": "default"}}],
                  "text": [{"properties": {"show": lit(bool(libelle))}}]}
        if libelle:
            ct = ACCENT if actif else "#FFFFFF"
            objets["text"] += [etat(e, text=lit(libelle), fontColor=couleur(ct), fontSize=lit(9), bold=lit(actif),
                                    fontFamily=lit("Segoe UI Semibold" if actif else "Segoe UI"),
                                    horizontalAlignment=lit("center"), verticalAlignment=lit("middle"))
                               for e in ("default", "hover", "selected")]
        self.ajouter(cle, x, y, w, h, {"visualType": "actionButton", "objects": objets}, vco={
            "background": [{"properties": {"show": lit(False)}}],
            "border": [{"properties": {"show": lit(False)}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {"top": lit(0), "bottom": lit(0), "left": lit(0), "right": lit(0)}}],
            "visualLink": [{"properties": {"show": lit(True), "type": lit("PageNavigation"),
                                           "navigationSection": lit(ident("page", cible))}}]})

    def legende_etats(self, x, y, w):
        """Rappel du code couleur, chaque mot dans sa couleur."""
        def bout(t, c, gras=False):
            return {"value": t, "textStyle": dict({"fontSize": "9pt", "color": c}, **({"fontWeight": "bold"} if gras else {}))}
        bouts = [bout("Code couleur :  ", GRIS_DOUX), bout("vert", VERT, True), bout(" normal  ·  ", GRIS_DOUX),
                 bout("ambre", ORANGE, True), bout(" à surveiller  ·  ", GRIS_DOUX), bout("rouge", ROUGE, True), bout(" agir  ·  ", GRIS_DOUX),
                 bout("gris", GRIS_ETAT, True), bout(" donnée trop ancienne pour conclure", GRIS_DOUX)]
        self.texte("", x, y, w, 22)
        self.visuels[-1]["visual"]["objects"]["general"][0]["properties"]["paragraphs"] = [
            {"textRuns": bouts, "horizontalTextAlignment": "right"}]

    def pastille(self, cle, etat, x, y, w=96, h=24):
        """Étiquette d'état : un mot blanc sur la couleur de l'état."""
        self.carte(cle, f"[État {etat}]", None, x, y, w, h, taille=9, couleur_v="#FFFFFF", couleur_fond_mesure=f"[Couleur {etat}]")
        vco = self.visuels[-1]["visual"]["visualContainerObjects"]
        vco["border"] = [{"properties": {"show": lit(True), "color": couleur_mesure(f"[Couleur {etat}]"), "radius": lit(12)}}]
        vco["padding"] = [{"properties": dict({k: lit(0) for k in ("bottom", "left", "right")}, top=lit(3))}]

    def texte_mesure(self, cle, mesure, x, y, w, h, taille=11, gras=False, fond=None):
        """Texte blanc lu dans une mesure (porté par le titre du visuel). fond : mesure de couleur, le texte devient une pastille."""
        self.ajouter(cle, x, y, w, h, {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": "", "textStyle": {"fontSize": "8pt"}}]}]}}]}}, vco={
            "title": [{"properties": {"show": lit(True), "text": {"expr": champ(mesure)}, "fontSize": lit(taille), "fontColor": couleur("#FFFFFF"),
                                      "bold": lit(gras), "fontFamily": lit("Segoe UI Semibold" if gras else "Segoe UI"),
                                      "alignment": lit("center" if fond else "left")}}],
            "background": [{"properties": dict({"show": lit(bool(fond)), "transparency": lit(0)},
                                               **({"color": couleur_mesure(fond)} if fond else {}))}],
            "border": [{"properties": {"show": lit(bool(fond)), "radius": lit(h // 2),
                                       **({"color": couleur_mesure(fond)} if fond else {})}}],
            "dropShadow": [{"properties": {"show": lit(False)}}],
            "padding": [{"properties": {"top": lit(max(0, round((h - taille * 1.95) / 2)) if fond else 0), "bottom": lit(0), "left": lit(0), "right": lit(0)}}]})

    def fond_tuile(self, cle, x, y, w, h):
        """Carte blanche à coins ronds et ombre légère, sous l'icône et le nom d'une page."""
        self.ajouter(cle, x, y, w, h, {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": "", "textStyle": {"fontSize": "8pt"}}]}]}}]}}, vco={
            "background": [{"properties": {"show": lit(True), "color": couleur("#FFFFFF"), "transparency": lit(0)}}],
            "border": [{"properties": {"show": lit(True), "color": couleur("#FFFFFF"), "radius": lit(14)}}],
            "dropShadow": OMBRE_DOUCE})

    def lisere(self, cle, x, y, w, h, couleur_f):
        """Petit aplat de couleur (zone de texte vide dont le fond est coloré)."""
        self.ajouter(cle, x, y, w, h, {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": "", "textStyle": {"fontSize": "8pt"}}]}]}}]}},
            vco={"background": [{"properties": {"show": lit(True), "color": couleur(couleur_f), "transparency": lit(0)}}],
                 "border": [{"properties": {"show": lit(False)}}],
                 "dropShadow": [{"properties": {"show": lit(False)}}]})

    def image(self, cle, x, y, w, h, fichier):
        self.ajouter(cle, x, y, w, h, {"visualType": "image", "objects": {
            "general": [{"properties": {"imageUrl": {"expr": {"ResourcePackageItem": {
                "PackageName": "RegisteredResources", "PackageType": 1, "ItemName": fichier}}}}}],
            "imageScaling": [{"properties": {"imageScalingType": lit("Fill")}}]}},
            vco={"background": [{"properties": {"show": lit(False)}}],
                 "border": [{"properties": {"show": lit(False)}}],
                 "dropShadow": [{"properties": {"show": lit(False)}}],
                 "padding": [{"properties": {"top": lit(0), "bottom": lit(0), "left": lit(0), "right": lit(0)}}]})

    def ajouter(self, cle, x, y, w, h, visual, vco=None, filtres=None):
        v = {"$schema": V_VISUEL, "name": ident(self.nom, cle),
             "position": {"x": x, "y": y, "z": len(self.visuels) * 1000, "height": h, "width": w,
                          "tabOrder": len(self.visuels) * 1000},
             "visual": visual}
        if vco:
            v["visual"]["visualContainerObjects"] = vco
        v["visual"].setdefault("drillFilterOtherVisuals", True)
        if filtres:
            v["filterConfig"] = {"filters": filtres}
        self.visuels.append(v)
        return v

    def forme(self, cle, x, y, w, h, couleur_f, opacite=0):
        self.ajouter(cle, x, y, w, h, {
            "visualType": "shape",
            "objects": {
                "general": [{"properties": {"shape": lit("rectangle")}}],
                "fill": [{"properties": {"fillColor": couleur(couleur_f), "transparency": lit(opacite)}}],
                "line": [{"properties": {"show": lit(False)}}],
                "rotation": [{"properties": {"angle": lit(0)}}],
            }}, vco={"background": [{"properties": {"show": lit(False)}}],
                     "border": [{"properties": {"show": lit(False)}}],
                     "dropShadow": [{"properties": {"show": lit(False)}}]})

    def texte(self, texte, x, y, w, h, taille=11, gras=False, couleur_t=TEXTE):
        style = {"fontSize": f"{taille}pt", "color": couleur_t}
        if gras:
            style["fontWeight"] = "bold"
        self.ajouter(f"texte{len(self.visuels)}", x, y, w, h, {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": [
                {"textRuns": [{"value": texte, "textStyle": style}]}]}}]},
        }, vco={"background": [{"properties": {"show": lit(False)}}],
                "border": [{"properties": {"show": lit(False)}}],
                "padding": [{"properties": {"top": lit(2), "bottom": lit(0), "left": lit(0), "right": lit(0)}}]})

    def carte(self, cle, mesure, titre, x, y, w=200, h=96, taille=24, couleur_v=None, fond=None, couleur_fond_mesure=None,
              couleur_texte_mesure=None, retour=False, etat=None, note=None):
        """etat : nom d'un état de ETATS (couleur du chiffre et mot sous le titre). note : sous-titre fixe."""
        if etat:
            couleur_texte_mesure = f"[Couleur {etat}]"
        labels = {"fontSize": lit(taille), "color": couleur(couleur_v or TEXTE),
                  "fontFamily": lit("Segoe UI Semibold"), "labelDisplayUnits": lit(1)}
        if couleur_texte_mesure:
            labels["color"] = couleur_mesure(couleur_texte_mesure)
        if retour:
            labels["fontFamily"] = lit("Segoe UI")
        objets = {"labels": [{"properties": labels}],
                  "categoryLabels": [{"properties": {"show": lit(False)}}],
                  "wordWrap": [{"properties": {"show": lit(bool(retour))}}]}
        vco = conteneur(titre, fond, sous_titre=note or ("état" if etat else None))
        if etat:
            vco["subTitle"][0]["properties"].update(text={"expr": champ(f"[État {etat}]")}, fontColor=couleur_mesure(f"[Couleur {etat}]"),
                                                    bold=lit(True))
        if etat or note:
            vco["padding"][0]["properties"].update(top=lit(6), bottom=lit(2))
        if couleur_fond_mesure:
            vco["background"] = [{"properties": {"show": lit(True), "color": couleur_mesure(couleur_fond_mesure),
                                                 "transparency": lit(0)}}]
            if titre:
                vco["title"][0]["properties"]["fontColor"] = couleur("#FFFFFF")
        return self.ajouter(cle, x, y, w, h, {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [projection(mesure)]}}},
            "objects": objets}, vco=vco)

    def segment(self, cle, colonne, titre, x, y, w=220, h=64, liste=False, unique=False, defaut=None, groupe=None):
        """defaut : valeur présélectionnée à l'ouverture ; None = aucune sélection, le sélecteur affiche « Tout »."""
        objets = {"data": [{"properties": {"mode": lit("Basic" if liste else "Dropdown")}}],
                  "header": [{"properties": {"show": lit(False)}}]}
        if unique:
            objets["selection"] = [{"properties": {"singleSelect": lit(True)}}]
        if defaut:
            t, c = colonne.split(".", 1)
            objets["general"] = [{"properties": {"filter": {"filter": {
                "Version": 2, "From": [{"Name": "s", "Entity": t, "Type": 0}],
                "Where": [{"Condition": {"In": {
                    "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": c}}],
                    "Values": [[{"Literal": {"Value": (f"{defaut}D" if isinstance(defaut, (int, float))
                                                       else "'" + defaut.replace("'", "''") + "'")}}]]}}}]}}}}]
        visuel = {"visualType": "slicer",
                  "query": {"queryState": {"Values": {"projections": [projection(colonne, active=True)]}}},
                  "objects": objets}
        if groupe:
            visuel["syncGroup"] = {"groupName": groupe, "fieldChanges": True, "filterChanges": True}
        return self.ajouter(cle, x, y, w, h, visuel, vco=conteneur(titre))

    def graphique(self, cle, type_v, x, y, w, h, titre, categorie, valeurs, serie=None, tri=None,
                  sous_titre=None, objets=None, noms=None, ref_line=None, legende=None, empile=False, axes=None):
        """axes : (titre de l'axe des catégories, titre de l'axe des valeurs)."""
        noms = noms or {}
        if empile:
            type_v = {"clusteredColumnChart": "columnChart", "clusteredBarChart": "barChart"}.get(type_v, type_v)
        qs = {"Category": {"projections": [projection(categorie, noms.get(categorie), active=True)]},
              "Y": {"projections": [projection(v, noms.get(v)) for v in valeurs]}}
        if serie:
            qs["Series"] = {"projections": [projection(serie, noms.get(serie))]}
        query = {"queryState": qs}
        if tri:
            ref, sens = tri
            query["sortDefinition"] = {"sort": [{"field": champ(ref), "direction": sens}], "isDefaultSort": False}
        obj_defaut = {}
        if type_v in ("lineChart", "areaChart"):
            obj_defaut = {
                "legend": [{"properties": {"show": lit(bool(serie)), "position": lit("Bottom"),
                                           "fontSize": lit(9), "labelColor": couleur(GRIS_DOUX)}}],
                "categoryAxis": [{"properties": {"show": lit(True), "fontSize": lit(9),
                                                 "labelColor": couleur(NEUTRE), "gridlineShow": lit(False), "showAxisTitle": lit(False)}}],
                "valueAxis": [{"properties": {"show": lit(True), "fontSize": lit(9),
                                              "labelColor": couleur(NEUTRE), "gridlineShow": lit(True), "showAxisTitle": lit(False),
                                              "labelDisplayUnits": lit(1),
                                              "gridlineStyle": lit(1), "gridlineColor": couleur(GRILLE)}}],
                "lineStyles": [{"properties": {"strokeWidth": lit(3), "showMarker": lit(True),
                                               "markerSize": lit(4)}}],
            }
        elif type_v in ("clusteredColumnChart", "clusteredBarChart", "stackedColumnChart", "columnChart", "barChart"):
            obj_defaut = {
                "legend": [{"properties": {"show": lit(bool(serie)), "position": lit("Bottom"),
                                           "fontSize": lit(9), "labelColor": couleur(GRIS_DOUX)}}],
                "categoryAxis": [{"properties": {"show": lit(True), "fontSize": lit(9),
                                                 "labelColor": couleur(NEUTRE), "showAxisTitle": lit(False)}}],
                "valueAxis": [{"properties": {"show": lit(True), "fontSize": lit(9),
                                              "labelColor": couleur(NEUTRE), "gridlineShow": lit(True), "showAxisTitle": lit(False),
                                              "labelDisplayUnits": lit(1),
                                              "gridlineStyle": lit(1), "gridlineColor": couleur(GRILLE)}}],
                "labels": [{"properties": {"show": lit(True), "fontSize": lit(8),
                                           "color": couleur(GRIS_DOUX), "labelDisplayUnits": lit(1)}}],
            }
        if ref_line is not None:
            val, label, col = ref_line
            obj_defaut.setdefault("referenceLine", []).append(
                {"properties": {"show": lit(True), "value": lit(val), "lineColor": couleur(col),
                                "transparency": lit(30), "style": lit(1),
                                "labelText": lit(label), "fontSize": lit(9), "horizontalPosition": lit("Left"),
                                "fontColor": couleur(col)}})
        if legende is not None and "legend" in obj_defaut:
            obj_defaut["legend"][0]["properties"]["show"] = lit(bool(legende))
        if empile and "labels" in obj_defaut:
            obj_defaut["labels"][0]["properties"]["show"] = lit(False)
        obj_defaut.update(objets or {})
        for nom_axe, titre_axe in zip(("categoryAxis", "valueAxis"), axes or ()):
            obj_defaut[nom_axe] = [{"properties": dict(obj_defaut[nom_axe][0]["properties"], showAxisTitle=lit(True), titleText=lit(titre_axe),
                                                       titleFontSize=lit(9), titleColor=couleur(GRIS_DOUX))}]
        visual = {"visualType": type_v, "query": query, "objects": obj_defaut}
        return self.ajouter(cle, x, y, w, h, visual, vco=conteneur(titre, sous_titre=sous_titre))

    def tableau(self, cle, x, y, w, h, titre, colonnes, noms=None, tri=None, formats=None, sous_titre=None,
                type_v="tableEx", lignes=None, colonnes_mat=None, largeur_col=None, taille=10, marge=4):
        noms = noms or {}
        if type_v == "pivotTable":
            qs = {"Rows": {"projections": [projection(r, noms.get(r), active=True) for r in lignes]},
                  "Columns": {"projections": [projection(c, noms.get(c), active=True) for c in colonnes_mat]},
                  "Values": {"projections": [projection(c, noms.get(c)) for c in colonnes]}}
        else:
            qs = {"Values": {"projections": [projection(c, noms.get(c)) for c in colonnes]}}
        query = {"queryState": qs}
        if tri:
            ref, sens = tri
            query["sortDefinition"] = {"sort": [{"field": champ(ref), "direction": sens}], "isDefaultSort": False}
        objets = {"grid": [{"properties": {"textSize": lit(taille), "gridVertical": lit(False),
                                          "gridHorizontal": lit(True), "gridHorizontalColor": couleur(GRILLE),
                                          "rowPadding": lit(marge), "outlineWeight": lit(0)}}],
                  "columnHeaders": [{"properties": {"fontSize": lit(10), "bold": lit(True),
                                                    "fontColor": couleur(TEXTE), "backColor": couleur("#F5F2ED"),
                                                    "outline": lit("None")}}],
                  "total": [{"properties": {"totals": lit(False)}}]}
        if formats:
            objets["values"] = formats
        if type_v == "pivotTable":
            objets["subTotals"] = [{"properties": {"rowSubtotals": lit(False), "columnSubtotals": lit(False)}}]
        if largeur_col:
            objets["columnWidth"] = [{"properties": {"value": lit(largeur_col)},
                                      "selector": {"metadata": qref(colonnes[0])}}]
            objets["columnFormatting"] = [{"properties": {"alignment": lit("Center")},
                                           "selector": {"metadata": qref(colonnes[0])}}]
            objets["columnHeaders"][0]["properties"]["alignment"] = lit("Center")
            objets["columnHeaders"][0]["properties"]["autoSizeColumnWidth"] = lit(False)
        return self.ajouter(cle, x, y, w, h, {"visualType": type_v, "query": query, "objects": objets},
                            vco=conteneur(titre, sous_titre=sous_titre))

    def carte_sat(self, cle, x, y, w, h, titre, sous_titre, fond, points, serie=None, taille=None, x_mes=None, y_mes=None,
                  objets=None, legende=False, bulle=-10, couleur_points="#FFB020", noms=None):
        """Nuage de points posé sur une image satellite : les axes sont calés sur l'emprise de l'image."""
        noms = noms or {}
        o, s, e, n = emprise(fond)
        qs = {"Category": {"projections": [projection(points, noms.get(points), active=True)]},
              "X": {"projections": [projection(x_mes, "Longitude")]},
              "Y": {"projections": [projection(y_mes, "Latitude")]}}
        if serie:
            qs["Series"] = {"projections": [projection(serie, noms.get(serie))]}
        if taille:
            qs["Size"] = {"projections": [projection(taille, noms.get(taille))]}
        axe = {"show": lit(False), "gridlineShow": lit(False), "showAxisTitle": lit(False)}
        obj = {
            "plotArea": [{"properties": {"transparency": lit(0), "image": {"image": {
                "name": lit(f"carte_{fond}.jpg"), "scaling": lit("Fit"),
                "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1,
                                                         "ItemName": f"carte_{fond}.jpg"}}}}}}}],
            "categoryAxis": [{"properties": dict(axe, start=lit(o), end=lit(e))}],
            "valueAxis": [{"properties": dict(axe, start=lit(s), end=lit(n))}],
            "legend": [{"properties": {"show": lit(bool(legende)), "position": lit("Top"), "fontSize": lit(9),
                                       "showTitle": lit(False)}}],
            "bubbles": [{"properties": {"bubbleSize": lit(bulle)}}],
            "fillPoint": [{"properties": {"show": lit(True)}}],
            "dataPoint": [{"properties": {"fill": couleur(couleur_points), "defaultColor": couleur(couleur_points)}}],
        }
        obj.update(objets or {})
        return self.ajouter(cle, x, y, w, h, {"visualType": "scatterChart", "query": {"queryState": qs}, "objects": obj},
                            vco=conteneur(titre, sous_titre=sous_titre))

    def segment_date(self, cle, x, y, w=200, h=86):
        """Sélecteur du jour de référence (calendrier) : vide, le tableau de bord montre le jour courant."""
        visuel = {"visualType": "slicer",
                  "query": {"queryState": {"Values": {"projections": [projection("Reference.date_ref", "Jour", active=True)]}}},
                  "objects": {"data": [{"properties": {"mode": lit("Before")}}],
                              "general": [{"properties": {"responsive": lit(False)}}],
                              "header": [{"properties": {"show": lit(False)}}],
                              "date": [{"properties": {"textSize": lit(8)}}],
                              "slider": [{"properties": {"show": lit(False)}}]},
                  "syncGroup": {"groupName": "reference", "fieldChanges": True, "filterChanges": True}}
        return self.ajouter(cle, x, y, w, h, visuel, vco=conteneur("Jour de référence"))

    def bandeau(self, y=64):
        """Bandeau d'état des données (couleur selon la fraîcheur)."""
        self.carte("bandeau", "[Bandeau]", None, 16, y, 1248, 36, taille=10,
                   couleur_v="#FFFFFF", couleur_fond_mesure="[Couleur bandeau]", retour=True)


def format_cellule(colonne, fond, texte):
    """Mise en forme conditionnelle d'une colonne (fond + texte) par des mesures de couleur."""
    return {"properties": {"backColor": couleur_mesure(fond), "fontColor": couleur_mesure(texte)},
            "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": qref(colonne)}}


TUILES = [("synthese", "Synthèse"), ("prevision", "Prévision à 7 jours"), ("temps_reel", "Surveillance"), ("simulateur", "Simulateur"),
          ("activite", "Activité des feux"), ("fiabilite", "Fiabilité"), ("qualite", "Qualité des données"), ("methode", "Méthode et limites")]
# zone -> point de prévision météo (latitude, longitude), voir sql/02_dimensions.sql
POINTS_ZONES = {"N1": (36.55, 8.65), "N2": (36.45, 9.45), "N3": (36.60, 10.50), "N4": (36.85, 8.75), "N5": (37.05, 9.50), "N6": (36.85, 10.75)}


def filtre_zone(code):
    """Filtre de visuel sur une seule zone."""
    return [{"name": ident("filtre", code), "field": champ("Zones.zone_code"), "type": "Categorical",
             "filter": {"Version": 2, "From": [{"Name": "z", "Entity": "Zones", "Type": 0}],
                        "Where": [{"Condition": {"In": {
                            "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "z"}}, "Property": "zone_code"}}],
                            "Values": [[{"Literal": {"Value": f"'{code}'"}}]]}}}]}}]


def page_accueil():
    """Peu de texte : la carte montre où, le grand chiffre combien, la pastille s'il faut agir ; puis les pages."""
    p = Page("accueil", "FireWatch BI", "Observatoire décisionnel des feux de végétation · nord de la Tunisie")
    p.onglet = "Accueil"
    haut = 56
    p.image("hero", 0, haut, 1280, 384, "carte_accueil.jpg")
    # Sélecteurs masqués : l'accueil suit le jour de référence et le seuil choisis sur les autres pages
    p.segment_date("s_ref", 1000, 70, 208, 60)["isHidden"] = True
    p.segment("s_seuil", "Seuil.seuil", "Seuil d'alerte", 1000, 134, 208, 60, unique=True, defaut=0.3, groupe="seuil")["isHidden"] = True

    p.texte("Où est le danger ?", 48, 84, 480, 56, taille=28, gras=True, couleur_t="#FFFFFF")
    p.texte_mesure("risque", "[Risque maximal (texte)]", 44, 146, 420, 118, taille=66, gras=True)
    p.texte_mesure("risque_zone", "[Zone du risque maximal (texte)]", 48, 268, 440, 46, taille=13)
    p.texte_mesure("etat", "[État zones à mobiliser]", 48, 314, 132, 32, taille=11, gras=True, fond="[Couleur zones à mobiliser]")
    p.texte("Valeur du jour (J+0) : non évaluée", 192, 318, 300, 26, taille=10, couleur_t="#FFFFFF")
    p.texte_mesure("fraicheur", "[État court (accueil)]", 1048, 72, 208, 28, taille=9, fond="[Couleur bandeau (accueil)]")

    # Les six zones à leur vraie position sur l'image, dans la couleur de leur état
    for code, (lat, lon) in POINTS_ZONES.items():
        x, y = (round(v) for v in position_accueil(lat, lon))
        v = p.carte(f"z_{code}", "[Probabilité de feu (réf.)]", None, x - 33, haut + y - 17, 66, 34, taille=14, couleur_v="#FFFFFF",
                    couleur_fond_mesure="[Couleur zones à mobiliser]")
        vco = v["visual"]["visualContainerObjects"]
        vco["border"] = [{"properties": {"show": lit(True), "color": couleur("#FFFFFF"), "radius": lit(17)}}]
        vco["padding"] = [{"properties": {k: lit(0) for k in ("top", "bottom", "left", "right")}}]
        v["filterConfig"] = {"filters": filtre_zone(code)}
        l = 7 * len(ZONES_NOMS[code]) + 22
        p.texte(ZONES_NOMS[code], x - l // 2, haut + y + 20, l, 22, taille=9, gras=True, couleur_t="#FFFFFF")
        p.visuels[-1]["visual"]["visualContainerObjects"].update(
            background=[{"properties": {"show": lit(True), "color": couleur("#141820"), "transparency": lit(40)}}],
            border=[{"properties": {"show": lit(True), "color": couleur("#141820"), "radius": lit(11)}}])
        p.visuels[-1]["visual"]["objects"]["general"][0]["properties"]["paragraphs"][0]["horizontalTextAlignment"] = "center"

    # Quatre chiffres, à cheval sur l'image
    for i, (mesure, titre) in enumerate([("[Zones à mobiliser]", "Zones à mobiliser"), ("[Détections (24 h)]", "Détections en 24 h"),
                                         ("[Détections (7 j)]", "Détections en 7 jours"), ("[AUC à J+1]", "AUC à J+1 (2026 reconstitué)")]):
        v = p.carte(f"k_{i}", mesure, titre, 48 + i * 302, 402, 278, 92, taille=26)
        vco = v["visual"]["visualContainerObjects"]
        vco["title"][0]["properties"].update(alignment=lit("center"), fontColor=couleur(GRIS_DOUX), bold=lit(False), fontSize=lit(10))
        vco["border"] = [{"properties": {"show": lit(True), "color": couleur("#FFFFFF"), "radius": lit(14)}}]
        vco["dropShadow"] = OMBRE_DOUCE

    # Les huit pages : une icône, un nom
    for i, (cible, titre) in enumerate(TUILES):
        x, y, l, h = 48 + (i % 4) * 302, 518 + (i // 4) * 90, 278, 74
        p.fond_tuile(f"f_{cible}", x, y, l, h)
        p.image(f"i_{cible}", x + 14, y + 14, 46, 46, f"icone_{cible}.png")
        p.texte(titre, x + 74, y + 23, l - 84, 30, taille=13, gras=True)
        p.bouton(f"b_{cible}", x, y, l, h, cible, tuile=True)
    return p


def page_synthese():
    p = Page("synthese", "Synthèse décisionnelle", "Situation du jour, recommandation et fiabilité de l'indice · nord de la Tunisie")
    p.bandeau()
    p.carte("decision", "[Décision du jour]", "Recommandation du jour", 16, 108, 812, 86, taille=11,
            couleur_v="#FFFFFF", couleur_fond_mesure="[Couleur décision]", retour=True)
    p.segment_date("s_ref", 840, 108, 208, 86)
    p.segment("s_seuil", "Seuil.seuil", "Seuil d'alerte (coût / perte)", 1056, 108, 208, 86, unique=True, defaut=0.3, groupe="seuil")
    y = 204
    p.carte("k_zones", "[Zones à mobiliser]", "Zones au-dessus du seuil", 16, y, 198, 86, taille=22, etat="zones à mobiliser")
    p.carte("k_proba", "[Probabilité max (réf.)]", "Probabilité maximale", 226, y, 198, 86, taille=22, note="jour même (J+0), non évalué")
    p.carte("k_24h", "[Détections (24 h)]", "Détections de feu (24 h)", 436, y, 198, 86, taille=22, etat="détections (24 h)")
    p.carte("k_7j", "[Détections (7 j)]", "Détections de feu (7 j)", 646, y, 198, 86, taille=22, etat="détections (7 j)")
    p.carte("k_sat", "[Satellites actifs]", "Satellites en service", 856, y, 198, 86, taille=22, etat="satellites")
    p.carte("k_gain", "[Gain à J+1]", "Gain sur la climatologie", 1066, y, 198, 86, taille=22, etat="gain à J+1")
    p.carte_sat("carte", 16, 300, 380, 336, "Carte du danger au jour de référence",
                "Un point par zone · plus il est gros et foncé, plus le danger est fort", "haut",
                "Zones.zone_code", taille="[Probabilité de feu (réf.)]", x_mes="[Longitude de la zone]", y_mes="[Latitude de la zone]",
                bulle=-15, noms={"Zones.zone_code": "Zone", "[Probabilité de feu (réf.)]": "Probabilité"},
                objets={"dataPoint": [{"properties": {"fill": couleur_mesure("[Couleur carte (réf.)]")},
                                       "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}],
                        "categoryLabels": [{"properties": {"show": lit(True), "color": couleur("#FFFFFF"), "fontSize": lit(11),
                                                           "enableBackground": lit(True), "backgroundColor": couleur("#1E1E1E"),
                                                           "backgroundTransparency": lit(35)}}]})
    fond = [format_cellule("[Classe de danger (réf.)]", "[Couleur classe (réf.)]", "[Couleur texte classe (réf.)]")]
    p.tableau("zones", 408, 300, 510, 336, "Danger par zone au jour de référence",
              ["Zones.zone", "[Classe de danger (réf.)]", "[Probabilité de feu (réf.)]", "[Rapport à la normale (réf.)]",
               "[Facteur principal (réf.)]"],
              noms={"Zones.zone": "Zone", "[Classe de danger (réf.)]": "Danger", "[Probabilité de feu (réf.)]": "Prob.",
                    "[Rapport à la normale (réf.)]": "× normale", "[Facteur principal (réf.)]": "Facteur dominant"},
              tri=("[Probabilité de feu (réf.)]", "Descending"), formats=fond, taille=11, marge=7,
              sous_titre="Danger élevé à partir de 30 % · × normale : rapport à la fréquence habituelle du mois")
    p.graphique("tendance", "lineChart", 930, 300, 334, 336, "Probabilité de feu de J-7 à J+7",
                "Dates.date_jour", ["[Probabilité (J-7 à J+7)]"], serie="Zones.zone_code",
                noms={"Dates.date_jour": "Jour", "[Probabilité (J-7 à J+7)]": "Probabilité", "Zones.zone_code": "Zone"},
                sous_titre="Mobiliser quand une courbe dépasse le seuil",
                axes=("Jour", "Probabilité de feu"))
    p.carte("fiab", "[Fiabilité (texte)]", None, 16, 646, 1248, 50, taille=10, couleur_v=TEXTE, fond="#EEF3EE", retour=True)
    return p


def page_prevision():
    p = Page("prevision", "Prévision à sept jours", "Où et quand mobiliser · probabilité de feu par zone, du jour de référence à J+7")
    p.segment("s_seuil", "Seuil.seuil", "Seuil d'alerte (coût / perte)", 16, 64, 210, 76, unique=True, defaut=0.3, groupe="seuil")
    p.segment_date("s_ref", 238, 64, 210, 76)
    p.carte("lecture", "[Lecture du seuil]", "Comment lire ce seuil", 460, 64, 612, 76, taille=10, retour=True)
    p.carte("k_mob", "[Jours-zone à mobiliser (7 j)]", "Alertes sur 7 jours", 1084, 64, 180, 76, taille=16, etat="jours-zone à mobiliser")
    fond = [format_cellule("[Probabilité (prévision)]", "[Couleur probabilité (prévision)]",
                           "[Couleur texte probabilité (prévision)]")]
    p.tableau("grille", 16, 150, 1248, 278, "Probabilité de feu par zone et par jour",
              ["[Probabilité (prévision)]"], type_v="pivotTable", lignes=["Zones.zone"], colonnes_mat=["Dates.jour_court"],
              noms={"Zones.zone": "Zone", "Dates.jour_court": "Jour", "[Probabilité (prévision)]": "Prob."},
              formats=fond, sous_titre="Plus la cellule est foncée, plus le danger est élevé · prévision météo ECMWF et activité satellite du jour précédent",
              largeur_col=132)
    fond2 = [format_cellule("[Action (prévision)]", "[Couleur action]", "[Couleur texte action]")]
    p.carte("plan_vide", "[Plan sans alerte (texte)]", "Plan de mobilisation selon le seuil choisi", 16, 438, 850, 266, taille=14, retour=True,
            note="Une case « Mobiliser » quand la probabilité prévue atteint le seuil")
    p.tableau("plan", 18, 486, 846, 216, None,
              ["[Action (prévision)]"], type_v="pivotTable", lignes=["Zones.zone"], colonnes_mat=["Dates.jour_court"],
              noms={"Zones.zone": " ", "Dates.jour_court": "Jour", "[Action (prévision)]": "Action"},
              formats=fond2, largeur_col=86)
    # Sans alerte, le tableau est vide et transparent : la phrase placée dessous se lit
    p.visuels[-1]["visual"]["visualContainerObjects"].update(background=[{"properties": {"show": lit(False)}}], border=[{"properties": {"show": lit(False)}}])
    p.graphique("normale", "clusteredBarChart", 878, 438, 386, 266, "Indice du jour et normale du mois",
                "Zones.zone_code", ["[Probabilité de feu (réf.)]", "[Normale saisonnière (réf.)]"],
                noms={"Zones.zone_code": "Zone", "[Probabilité de feu (réf.)]": "Indice du jour", "[Normale saisonnière (réf.)]": "Normale du mois"},
                legende=True,
                axes=("Zone", "Probabilité de feu"))
    return p


def page_temps_reel():
    p = Page("temps_reel", "Surveillance en temps quasi réel", "Détections de feu par satellite sur les trente derniers jours · collecte environ toutes les 6 h, retard signalé au-delà de 12 h")
    p.bandeau()
    y = 108
    p.carte("k_24h", "[Détections (24 h)]", "Détections de feu (24 h)", 16, y, 186, 80, taille=18, etat="détections (24 h)")
    p.carte("k_7j", "[Détections (7 j)]", "Détections de feu (7 j)", 212, y, 186, 80, taille=18, etat="détections (7 j)")
    p.carte("k_dern", "[Dernière détection]", "Dernière détection", 408, y, 200, 80, taille=14)
    p.carte("k_sat", "[Satellites (texte)]", "Satellites en service", 618, y, 226, 80, taille=14, etat="satellites", retour=True)
    p.carte("k_pass", "[Dernier passage de la chaîne]", "Dernier passage", 854, y, 200, 80, taille=14, etat="mise à jour")
    p.carte("k_int", "[Intervalle max sur 7 jours (h)]", "Plus long écart, 7 j (h)", 1064, y, 200, 80, taille=18, etat="intervalle de collecte")
    p.carte_sat("carte", 16, 198, 600, 506, "Position des détections des trente derniers jours",
                "Image satellite · un point par détection · taille : puissance radiative", "haut",
                "Detections.detection_key", taille="[FRP (30 j)]", x_mes="[Longitude (30 j)]", y_mes="[Latitude (30 j)]",
                bulle=-28, noms={"Detections.detection_key": "Détection", "[FRP (30 j)]": "Puissance (MW)"})
    p.graphique("jours", "clusteredColumnChart", 628, 198, 636, 240, "Détections de feu par jour et par satellite",
                "Dates.date_jour", ["[Détections (30 j)]"], serie="Detections.satellite",
                noms={"Dates.date_jour": "Jour", "[Détections (30 j)]": "Détections", "Detections.satellite": "Satellite"},
                sous_titre="repères", empile=True,
                axes=("Jour", "Détections"))
    p.visuels[-1]["visual"]["visualContainerObjects"]["subTitle"][0]["properties"]["text"] = {"expr": champ("[Repères (texte)]")}
    p.tableau("liste", 628, 448, 636, 256, "Dernières détections",
              ["Detections.observation_utc", "Zones.zone", "Detections.satellite", "Detections.frp_mw",
               "Detections.confiance_niveau", "[Détections (30 j)]"],
              noms={"Detections.observation_utc": "Observé le", "Zones.zone": "Zone", "Detections.satellite": "Satellite",
                    "Detections.frp_mw": "MW", "Detections.confiance_niveau": "Confiance", "[Détections (30 j)]": "Nb"},
              tri=("Detections.observation_utc", "Descending"))
    return p


def page_activite():
    p = Page("activite", "Activité des feux", "Détections retenues depuis 2024 · volume, saison, zones et satellites")
    # Sans valeur par défaut, ces trois sélecteurs s'ouvrent sur « Tout » : la page montre toutes les années
    p.segment("s_annee", "Dates.annee", "Année", 16, 64, 130, 76)
    p.segment("s_zone", "Zones.zone", "Zone", 154, 64, 190, 76)
    p.segment("s_sat", "Detections.satellite", "Satellite", 352, 64, 150, 76)
    y = 64
    p.carte("k_feux", "[Détections de feu]", "Détections de feu", 512, y, 164, 76, taille=18)
    p.carte("k_jours", "[Jours avec feu]", "Jours avec feu", 686, y, 132, 76, taille=18)
    p.carte("k_frp", "[Puissance radiative totale (MW)]", "Puissance (MW)", 828, y, 136, 76, taille=18)
    p.carte("k_conf", "[Part confiance élevée]", "Confiance haute", 974, y, 144, 76, taille=18)
    p.carte("k_nuit", "[Part détections nuit]", "De nuit", 1128, y, 136, 76, taille=18)
    p.carte_sat("carte", 16, 150, 640, 554, "Localisation des détections",
                "Image satellite · un point par détection · les sélecteurs Année, Zone et Satellite filtrent la carte", "haut",
                "Detections.detection_key", x_mes="[Longitude (point)]", y_mes="[Latitude (point)]", bulle=-30,
                noms={"Detections.detection_key": "Détection"})
    p.graphique("mois", "clusteredColumnChart", 668, 150, 596, 180, "Détections de feu par mois",
                "Dates.mois_court", ["[Détections de feu]"], serie="Dates.annee",
                noms={"Dates.mois_court": "Mois", "Dates.annee": "Année"},
                sous_titre="mois",
                objets={"labels": [{"properties": {"show": lit(False)}}]},
                axes=("Mois", "Nombre"))
    p.visuels[-1]["visual"]["visualContainerObjects"]["subTitle"][0]["properties"]["text"] = {"expr": champ("[Mois les plus touchés (texte)]")}
    marge = {"categoryAxis": [{"properties": {"show": lit(True), "fontSize": lit(9), "labelColor": couleur(NEUTRE),
                                              "showAxisTitle": lit(False), "maxMarginFactor": lit(45)}}]}
    sans_axe = {"valueAxis": [{"properties": {"show": lit(False), "gridlineShow": lit(False), "showAxisTitle": lit(False)}}]}
    p.graphique("zones", "clusteredBarChart", 668, 340, 322, 190, "Détections de feu par zone", "Zones.zone",
                ["[Détections de feu]"], tri=("[Détections de feu]", "Descending"), noms={"Zones.zone": "Zone"},
                objets=dict(marge, **dict(sans_axe, valueAxis=[{"properties": dict(sans_axe["valueAxis"][0]["properties"], end=lit(5000))}])))
    p.graphique("sat", "clusteredBarChart", 1002, 340, 262, 190, "Jours-zone avec feu par satellite",
                "Detections.satellite", ["[Jours-zone avec feu (détections)]"],
                noms={"Detections.satellite": "Satellite", "[Jours-zone avec feu (détections)]": "Jours-zone"},
                sous_titre="Toute la période, jusqu'à aujourd'hui", objets=dict(marge, **sans_axe))
    p.graphique("type", "clusteredBarChart", 668, 540, 596, 164, "Détections de feu par niveau de confiance et moment de la journée",
                "Detections.confiance_niveau", ["[Détections de feu]"], serie="Detections.moment",
                noms={"Detections.confiance_niveau": "Confiance", "Detections.moment": "Moment"},
                tri=("[Détections de feu]", "Descending"), empile=True,
                objets=dict(sans_axe, legend=[{"properties": {"show": lit(True), "position": lit("Right"), "fontSize": lit(9)}}],
                            labels=[{"properties": {"show": lit(True), "fontSize": lit(8), "labelDisplayUnits": lit(1)}}]))
    return p


def page_fiabilite():
    p = Page("fiabilite", "Fiabilité de l'indice", "Prévisions de 2026 reconstituées a posteriori, J+1 à J+7, confrontées aux satellites · coefficients appris sur 2024-2025")
    y = 64
    p.carte("k_n", "[Prévisions vérifiées]", "Prévisions vérifiées", 16, y, 180, 80, taille=18, note="reconstituées, 2026")
    p.carte("k_auc", "[AUC à J+1]", "AUC à J+1", 208, y, 150, 80, taille=18, etat="AUC")
    p.carte("k_gain1", "[Gain à J+1]", "Gain à J+1", 370, y, 160, 80, taille=18, etat="gain à J+1")
    p.carte("k_gain7", "[Gain à J+7]", "Gain à J+7", 542, y, 160, 80, taille=18, etat="gain à J+7")
    p.carte("k_biais", "[Biais à J+1]", "Biais à J+1", 714, y, 160, 80, taille=18, note="toute l'année 2026")
    p.carte("direct", "[Résultats en direct (texte)]", None, 16, 150, 1248, 38, taille=10, couleur_v=TEXTE, fond="#FBEFE6", retour=True)
    p.carte("k_gf", "[Garde-fou (verdict)]", "Verdict du garde-fou", 886, y, 378, 80, taille=13, etat="garde-fou")
    p.graphique("brier", "clusteredColumnChart", 16, 194, 620, 200, "Erreur de prévision selon l'échéance (score de Brier, plus bas = meilleur)",
                "FiabiliteEcheance.echeance", ["[Brier de l'indice]", "[Brier de la climatologie]"],
                noms={"FiabiliteEcheance.echeance": "Échéance", "[Brier de l'indice]": "Indice FireWatch",
                      "[Brier de la climatologie]": "Climatologie par zone et par mois"},
                sous_titre="L'indice reste meilleur que la climatologie jusqu'à sept jours d'avance", legende=True,
                axes=("Échéance de la prévision", "Score de Brier"))
    p.graphique("auc", "lineChart", 648, 194, 300, 200, "Pouvoir de discrimination (AUC)",
                "FiabiliteEcheance.echeance", ["[AUC (vérification)]"],
                noms={"FiabiliteEcheance.echeance": "Échéance", "[AUC (vérification)]": "AUC"},
                sous_titre="1 = parfait, 0,5 = hasard",
                objets={"valueAxis": [{"properties": {"show": lit(True), "fontSize": lit(9), "labelColor": couleur(NEUTRE),
                                                      "start": lit(0.5), "end": lit(1), "showAxisTitle": lit(False),
                                                      "gridlineShow": lit(True), "gridlineColor": couleur(GRILLE)}}]},
                axes=("Échéance", "AUC"))
    p.graphique("gain", "clusteredColumnChart", 960, 194, 304, 200, "Gain sur la climatologie",
                "FiabiliteEcheance.echeance", ["[Gain sur la climatologie]"],
                noms={"FiabiliteEcheance.echeance": "Échéance", "[Gain sur la climatologie]": "Gain"},
                sous_titre="Part de l'erreur supprimée",
                axes=("Échéance", "Gain"))
    p.graphique("classe", "clusteredColumnChart", 16, 402, 620, 302, "Ce que l'indice annonce et ce qui se produit (prévisions à J+1)",
                "FiabiliteClasse.classe_danger", ["[Probabilité annoncée (J+1)]", "[Fréquence observée (J+1)]"],
                noms={"FiabiliteClasse.classe_danger": "Classe de danger", "[Probabilité annoncée (J+1)]": "Probabilité annoncée",
                      "[Fréquence observée (J+1)]": "Fréquence de feu observée"},
                sous_titre="Légère sous-estimation : le feu est un peu plus fréquent qu'annoncé, surtout dans la classe « modéré »", legende=True,
                axes=("Classe de danger annoncée", "Probabilité / fréquence"))
    p.tableau("gf", 648, 402, 616, 126, "Garde-fou : biais à J+1 sur les 180 derniers jours seulement",
              ["GardeFou.date_calcul", "GardeFou.nb_previsions", "GardeFou.biais", "GardeFou.z_biais", "GardeFou.decision"],
              noms={"GardeFou.date_calcul": "Calcul du", "GardeFou.nb_previsions": "Prévisions", "GardeFou.biais": "Biais",
                    "GardeFou.z_biais": "Écart réduit", "GardeFou.decision": "Décision"},
              tri=("GardeFou.date_calcul", "Descending"),
              sous_titre="Autre période que le biais annuel ci-dessus, donc autre valeur · correction si l'écart réduit dépasse 3")
    p.tableau("sat", 648, 536, 616, 168, "Apport de chaque satellite (01/01/2024 au 02/11/2026, période commune)",
              ["Satellites.satellite", "Satellites.etat", "[Détections (satellite)]", "[Jours-zone avec feu (satellite)]", "[Part des jours-zone vus]"],
              noms={"Satellites.satellite": "Satellite", "Satellites.etat": "État actuel", "[Détections (satellite)]": "Détections",
                    "[Jours-zone avec feu (satellite)]": "Jours-zone avec feu", "[Part des jours-zone vus]": "Part vue"}, marge=3)
    return p


def page_scenarios():
    # Page conservée mais masquée, sans lien : le modèle U-Net réagit mal à la météo (14 départs-scénarios sur 17 sans croissance)
    # et ses surfaces n'ont jamais été comparées à des feux réels (calcul refait à l'identique le 02/01/2027). Les valeurs SHAP expliquent ce même modèle : elles suivent la même décision.
    p = Page("scenarios", "Scénarios de propagation", "Expérimental : sorties d'un modèle U-Net dont la réaction à la météo n'est pas validée")
    p.masquee = True
    p.segment("s_depart", "Simulations.depart", "Départ de feu simulé", 16, 64, 300, 76, unique=True, defaut=DEPART_DEFAUT)
    p.carte("k_pire", "[Scénario le plus défavorable]", "Scénario le plus défavorable", 328, 64, 400, 76, taille=14, retour=True)
    p.carte("k_ecart", "[Écart entre scénarios]", "Écart entre scénarios", 740, 64, 220, 76, taille=18)
    p.carte("k_dist", "[Distance max (km)]", "Portée du front (km)", 972, 64, 292, 76, taille=18)
    p.graphique("courbe", "lineChart", 16, 150, 760, 236, "Surface brûlée cumulée depuis le départ du feu",
                "SimulationPas.indice_pas", ["[Surface cumulée (ha)]"], serie="Simulations.scenario_libelle",
                noms={"SimulationPas.indice_pas": "Jour", "[Surface cumulée (ha)]": "Surface cumulée (ha)", "Simulations.scenario_libelle": "Scénario"},
                axes=("Jour de simulation", "Hectares"))
    p.tableau("resume", 788, 150, 476, 236, "Résultats par scénario",
              ["Simulations.scenario_libelle", "[Surface finale (ha)]", "[Facteur de croissance]", "[Distance max (km)]"],
              noms={"Simulations.scenario_libelle": "Scénario", "[Surface finale (ha)]": "Surface (ha)",
                    "[Facteur de croissance]": "× initiale", "[Distance max (km)]": "Portée (km)"},
              tri=("[Surface finale (ha)]", "Descending"))
    p.graphique("shap", "clusteredBarChart", 16, 396, 1248, 308,
                "Facteurs d'influence : effet de chaque variable météo sur la surface (valeurs SHAP, en hectares)",
                "SimulationShap.libelle", ["[Effet de la variable (ha)]"], tri=("[Effet de la variable (ha)]", "Descending"),
                noms={"SimulationShap.libelle": "Variable", "[Effet de la variable (ha)]": "Effet (ha)"},
                sous_titre="Moyenne des cinq scénarios · cliquer sur un scénario du tableau pour voir le sien · positif : aggrave le feu, négatif : le limite",
                objets={"categoryAxis": [{"properties": {"show": lit(True), "fontSize": lit(10), "labelColor": couleur(TEXTE),
                                                         "showAxisTitle": lit(False), "maxMarginFactor": lit(30)}}]},
                axes=("Variable météo", "Effet sur la surface (ha)"))
    return p


def couleurs_contours():
    """Une couleur par contour du simulateur (série Front.contour)."""
    def sel(valeur, c):
        return {"properties": {"fill": couleur(c)},
                "selector": {"data": [{"scopeId": {"Comparison": {
                    "ComparisonKind": 0, "Left": champ("Front.contour"),
                    "Right": {"Literal": {"Value": "'" + valeur + "'"}}}}}]}}
    return [sel(k, v) for k, v in COULEUR_CONTOUR.items()]


def page_simulateur():
    p = Page("simulateur", "Simulateur de propagation",
             "Calcul théorique, non validé sur des feux réels · contours atteints en 1, 2, 3, 6 et 12 h sans intervention, par vent d'au moins 20 km/h")
    y = 64
    p.segment("s_depart", "Departs.libelle", "1. Lieu de départ du feu", 16, y, 236, 72, unique=True, defaut=DEPART_SIM_DEFAUT)
    p.segment("s_mode", "SourceMeteo.mode", "2. Météo utilisée", 262, y, 176, 72, unique=True, defaut=DEMO.get("mode", "Météo du jour"))
    p.segment("s_vent", "Vent.vent_kmh", "Vent (km/h)", 448, y, 120, 72, unique=True, defaut=DEMO.get("vent", 30))
    p.segment("s_dir", "DirectionVent.secteur", "Vent venant du", 578, y, 152, 72, unique=True, defaut="Nord-ouest")
    p.segment("s_hum", "Humidite.humidite_pct", "Humidité (%)", 740, y, 120, 72, unique=True, defaut=DEMO.get("humidite", 30))
    p.segment("s_temp", "Temperature.temperature_c", "Température (°C)", 870, y, 160, 72, unique=True, defaut=DEMO.get("temperature", 30))
    p.segment_date("s_ref", 1040, y, 224, 72)
    # Les réglages qui ne servent pas dans le mode choisi deviennent gris et leur titre le dit
    for v, titre, fond in zip(p.visuels[-5:], ("vent", "direction", "humidité", "température", "jour"), ["réglages"] * 4 + ["jour"]):
        vco = v["visual"]["visualContainerObjects"]
        vco["title"][0]["properties"].update(text={"expr": champ(f"[Sim titre {titre}]")}, fontSize=lit(10))
        vco["background"][0]["properties"]["color"] = couleur_mesure(f"[Sim fond {fond}]")
        if fond == "réglages":
            vco["title"][0]["properties"]["fontColor"] = couleur_mesure("[Sim texte réglages]")
    p.carte("lecture", "[Sim lecture]", None, 16, 144, 1248, 76, taille=10, couleur_v=TEXTE, fond="#FBEFE6", retour=True)
    p.carte_sat("carte", 16, 228, 640, 476, "Où le feu peut aller",
                "Chaque contour est la limite atteinte par le feu au bout du délai indiqué · météo supposée constante",
                "large", "Front.point_id", serie="Front.contour", x_mes="[Sim point longitude]", y_mes="[Sim point latitude]",
                legende=True, bulle=-24, noms={"Front.point_id": "Point", "Front.contour": "Délai"},
                objets={"dataPoint": couleurs_contours()})
    p.carte("k_vit", "[Sim vitesse (texte)]", "Vitesse du front (km/h)", 668, 228, 190, 72, taille=20)
    p.carte("k_dist", "[Sim distance en 6 h (texte)]", "Distance en 6 h (km)", 868, 228, 190, 72, taille=20)
    p.carte("k_surf", "[Sim surface en 6 h (texte)]", "Surface en 6 h (ha)", 1068, 228, 196, 72, taille=20)
    axe = {"show": lit(False), "showAxisTitle": lit(False), "gridlineShow": lit(False)}
    vco = conteneur("Forme du front", fond="#2B2B2B", sous_titre="Nord en haut · point blanc : départ du feu")
    vco["title"][0]["properties"]["text"] = {"expr": champ("[Sim titre du plan]")}
    vco["title"][0]["properties"]["fontColor"] = couleur("#FFFFFF")
    vco["subTitle"][0]["properties"]["fontColor"] = couleur("#D8D8D8")
    p.ajouter("zoom", 668, 308, 300, 216, {
        "visualType": "scatterChart",
        "query": {"queryState": {
            "Category": {"projections": [projection("Front.point_id", "Point", active=True)]},
            "Series": {"projections": [projection("Front.contour", "Délai")]},
            "X": {"projections": [projection("[Sim plan est]", "Est")]},
            "Y": {"projections": [projection("[Sim plan nord]", "Nord")]}}},
        "objects": {
            "legend": [{"properties": {"show": lit(False)}}],
            "categoryAxis": [{"properties": dict(axe, start=lit(-0.57 * RATIO_ZOOM), end=lit(0.57 * RATIO_ZOOM))}],
            "valueAxis": [{"properties": dict(axe, start=lit(-0.57), end=lit(0.57))}],
            "bubbles": [{"properties": {"bubbleSize": lit(-35)}}],
            "fillPoint": [{"properties": {"show": lit(True)}}],
            "plotArea": [{"properties": {"transparency": lit(0)}}],
            "dataPoint": couleurs_contours(),
        }}, vco=vco)
    p.tableau("echeances", 978, 308, 286, 232, "Étendue du feu selon le délai",
              ["Front.contour", "[Sim distance parcourue (km)]", "[Sim largeur (km)]", "[Sim surface (ha)]"],
              noms={"Front.contour": "Délai", "[Sim distance parcourue (km)]": "Avancée", "[Sim largeur (km)]": "Largeur",
                    "[Sim surface (ha)]": "Surface"}, marge=3, sous_titre="Avancée et largeur en km, surface en ha")
    p.tableau("localites", 668, 548, 596, 156, "Localités atteintes en moins de 24 h si la météo se maintient",
              ["Localites.nom", "[Sim arrivée]", "[Sim distance de la localité (km)]", "[Sim arrivée (h)]"],
              noms={"Localites.nom": "Localité", "[Sim arrivée]": "Atteinte en", "[Sim distance de la localité (km)]": "Distance (km)",
                    "[Sim arrivée (h)]": "Délai (h)"},
              tri=("[Sim arrivée (h)]", "Ascending"),
              sous_titre="Ordre de grandeur : le calcul ignore le relief, la végétation et les moyens de lutte")
    return p


def page_qualite():
    p = Page("qualite", "Qualité des données et chaîne de collecte", "Fraîcheur, continuité, rejets et contrôles de la chaîne de collecte")
    p.bandeau()
    y = 108
    p.carte("k_maj", "[Dernière mise à jour]", "Dernière mise à jour", 16, y, 200, 80, taille=14, etat="mise à jour")
    p.carte("k_pass", "[Passages sur 7 jours]", "Passages en 7 jours", 228, y, 200, 80, taille=22)
    p.carte("k_echec", "[Lots en échec]", "Chargements en échec", 440, y, 200, 80, taille=18, etat="lots en échec")
    p.carte("k_rejet", "[Taux de rejet]", "Taux de rejet", 652, y, 200, 80, taille=22)
    p.carte("k_part", "[Part retenue]", "Détections retenues", 864, y, 200, 80, taille=22)
    p.carte("k_ctrl", "[Contrôles non conformes]", "Contrôles en écart", 1076, y, 188, 80, taille=18, etat="contrôles")
    p.graphique("continuite", "clusteredColumnChart", 16, 198, 620, 200, "Continuité de la collecte : passages réussis par jour",
                "Continuite.jour", ["[Passages]"], noms={"Continuite.jour": "Jour", "[Passages]": "Passages"},
                sous_titre="Environ un passage toutes les 6 h sur GitHub Actions · retard signalé au-delà de 12 h",
                axes=("Jour", "Passages réussis"))
    p.tableau("controles", 648, 198, 616, 200, "Trois règles de la chaîne recalculées une seconde fois dans la base",
              ["Controles.regle", "Controles.resultat", "Controles.ecarts", "Controles.total", "Controles.execute_le"],
              noms={"Controles.regle": "Règle vérifiée", "Controles.resultat": "Résultat", "Controles.ecarts": "Écarts",
                    "Controles.total": "Lignes", "Controles.execute_le": "Vérifié le"})
    p.tableau("detections", 16, 408, 620, 296, "Tri des détections brutes depuis 2024",
              ["QualiteDetections.motif", "[Détections brutes]", "[Détections retenues]"],
              noms={"QualiteDetections.motif": "Décision", "[Détections brutes]": "Détections reçues", "[Détections retenues]": "Détections gardées"},
              tri=("[Détections brutes]", "Descending"), marge=8)
    p.tableau("lots", 648, 408, 616, 296, "Derniers chargements",
              ["Lots.debut", "Lots.source", "Lots.resultat", "[Lignes lues]", "[Lignes chargées]"],
              noms={"Lots.debut": "Début", "Lots.source": "Source", "Lots.resultat": "Résultat",
                    "[Lignes lues]": "Lignes lues", "[Lignes chargées]": "Chargées"},
              tri=("Lots.debut", "Descending"), sous_titre="Du plus récent au plus ancien · faire défiler pour voir la suite")
    return p


def page_methode():
    """Sources, chaîne, modèle, résultats et limites : tout ce qu'il faut pour juger les chiffres des autres pages."""
    p = Page("methode", "Méthode et limites", "D'où viennent les chiffres, comment ils sont vérifiés et ce que l'outil ne sait pas faire")
    p.onglet = "Méthode et limites"

    def bloc(x, y, w, h, titre, points):
        p.ajouter(f"bloc{len(p.visuels)}", x, y, w, h, {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": "• " + debut + " : ", "textStyle": {"fontSize": "10pt", "color": TEXTE, "fontWeight": "bold"}},
                          {"value": suite, "textStyle": {"fontSize": "10pt", "color": TEXTE}}]} for debut, suite in points]}}]}}, vco=conteneur(titre))

    bloc(16, 64, 618, 212, "1. Sources et chaîne", [
        ("Feux", "points chauds des satellites S-NPP, NOAA-20 et NOAA-21 (NASA FIRMS, VIIRS 375 m). Les sources fixes, comme l'industrie, et les points hors de Tunisie sont écartés."),
        ("Météo", "Open-Meteo, réanalyse ERA5 pour le passé et modèle ECMWF pour la prévision, un point par zone."),
        ("Chaîne", "GitHub Actions, Kafka, Talend, PostgreSQL (Neon), puis Power BI. Un passage environ toutes les 6 h, retard signalé au-delà de 12 h."),
    ])
    bloc(646, 64, 618, 212, "2. Modèle", [
        ("Indice", "régression logistique qui donne la probabilité qu'un satellite détecte au moins un feu dans la zone ce jour-là."),
        ("Variables", "saison de la zone, température maximale, humidité minimale, feu la veille, jours avec feu sur sept jours. Ni le vent ni la pluie n'entrent dans l'indice."),
        ("Coefficients", "appris sur 2024-2025, non modifiés au vu de 2026. Le choix des variables avait tenu compte de 2026 ; refait sur 2024-2025 seul, il est le même."),
    ])
    bloc(16, 286, 618, 262, "3. Résultats", [
        ("Nature", "prévisions de 2026 reconstituées a posteriori avec la météo prévue à l'époque et le tri des détections du temps réel. Ce ne sont pas des prévisions publiées à l'avance."),
        ("Calibration", "légère sous-estimation, surtout dans la classe « modéré » : 21 % annoncés, 25 % observés à J+1. Le modèle n'a pas été recalibré."),
        ("Autres années", "en 2025, erreur réduite de 7,4 % à J+1. En 2024, l'indice fait moins bien que la climatologie : erreur augmentée de 11,9 % et danger surestimé de 10 points. Ces deux années ont servi à l'apprentissage."),
        ("Simulateur", "formule publiée, comparée à 30 feux réels choisis par une règle fixée d'avance, tous par vent faible : surface surestimée d'environ 50 fois, direction pas meilleure que le hasard. Il ne répond donc plus sous 20 km/h. Au-dessus, il n'a été comparé à aucun feu tunisien. De juin à octobre 2026, seules 13 journées-zone sur 918 étaient dans ce domaine."),
    ])
    bloc(646, 286, 618, 262, "4. Limites", [
        ("En direct", "trop peu de prévisions arrivées à échéance pour conclure (compte à jour ci-dessous)."),
        ("Détections d'archive", "les prévisions reconstituées s'appuient sur elles ; elles peuvent différer un peu de celles reçues en temps réel."),
        ("J+1", "la météo des heures du soir peut venir d'un calcul publié juste après minuit. Le jour même (J+0) n'est pas évalué."),
        ("Satellites", "ils ne voient que les feux actifs à leur passage et sans nuages. Une détection n'est pas un incendie confirmé au sol."),
        ("Usage", "projet étudiant d'aide à la décision ; il ne remplace pas les services officiels."),
    ])
    p.carte("fiab", "[Fiabilité (texte)]", "Prévisions reconstituées", 16, 558, 1248, 68, taille=10, couleur_v=TEXTE, fond="#EEF3EE", retour=True)
    p.carte("direct", "[Résultats en direct (texte)]", "Prévisions émises en direct", 16, 636, 1248, 68, taille=10, couleur_v=TEXTE, fond="#FBEFE6", retour=True)
    return p


THEME = {
    "name": "FireWatch",
    "dataColors": ["#B4441B", "#3B7E8C", "#1F3A5F", "#6B8E23", "#8E5EA2", "#C9A26B",
                   "#5A6B7B", "#A62B1F", "#2E7D5B", "#A9B8A0"],
    "foreground": TEXTE, "background": "#FFFFFF", "tableAccent": ACCENT,
    "good": "#2E7D5B", "neutral": "#9A6700", "bad": "#A62B1F",
    "maximum": "#6B1A12", "center": "#D46F33", "minimum": "#F3D9C4",
    "textClasses": {
        "title": {"fontFace": "Segoe UI Semibold", "fontSize": 11, "color": TEXTE},
        "label": {"fontFace": "Segoe UI", "fontSize": 10, "color": TEXTE},
        "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 24, "color": TEXTE},
        "header": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": TEXTE},
    },
    "visualStyles": {
        "page": {"*": {"background": [{"color": {"solid": {"color": FOND}}, "transparency": 0}],
                       "outspace": [{"color": {"solid": {"color": FOND}}}]}},
        "card": {"*": {
            "labels": [{"fontSize": 24, "fontFamily": "Segoe UI Semibold", "color": {"solid": {"color": TEXTE}}}],
            "categoryLabels": [{"show": False}],
        }},
        "slicer": {"*": {
            "data": [{"fontSize": 10}],
            "selection": [{"selectAllCheckboxEnabled": False}],
        }},
        "lineChart": {"*": {
            "lineStyles": [{"strokeWidth": 3, "showMarker": True}],
        }},
        "tableEx": {"*": {
            "grid": [{"gridVertical": False, "outlineWeight": 0, "textSize": 10}],
            "columnHeaders": [{"fontSize": 10, "bold": True, "outline": "None",
                               "backColor": {"solid": {"color": "#F5F2ED"}}}],
            "values": [{"fontSize": 10}],
            "total": [{"show": False}],
        }},
    },
}


def mesures_coordonnees():
    MESURES.extend([
        ("2. Feux", "Longitude (point)", "AVERAGE(Detections[longitude])", "0.000", "Longitude moyenne (une détection = un point)."),
        ("2. Feux", "Latitude (point)", "AVERAGE(Detections[latitude])", "0.000", "Latitude moyenne (une détection = un point)."),
    ])


def toutes_les_pages():
    return [page_accueil(), page_synthese(), page_prevision(), page_temps_reel(), page_simulateur(), page_activite(), page_fiabilite(),
            page_scenarios(), page_qualite(), page_methode()]


def generer_rapport():
    if RAPPORT.exists():
        shutil.rmtree(RAPPORT)
    ecrire(RAPPORT / "definition.pbir", {
        "$schema": f"{SCHEMA}/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NOM}.SemanticModel"}}})
    ecrire(RAPPORT / ".platform", {
        "$schema": f"{SCHEMA}/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": NOM},
        "config": {"version": "2.0", "logicalId": tag("logical", "rapport")}})
    d = RAPPORT / "definition"
    ecrire(d / "version.json", {"$schema": f"{SCHEMA}/item/report/definition/versionMetadata/1.0.0/schema.json",
                                "version": "2.0.0"})
    base = ICI / "CY24SU10.json"
    shutil.copy(base, ecrire_dir(RAPPORT / "StaticResources" / "SharedResources" / "BaseThemes") / "CY24SU10.json")
    ecrire(RAPPORT / "StaticResources" / "RegisteredResources" / "FireWatch.json", THEME)
    fonds = sorted((ICI / "fonds").glob("carte_*.jpg")) + sorted((ICI / "fonds").glob("icone_*.png"))
    for f in fonds:
        shutil.copy(f, RAPPORT / "StaticResources" / "RegisteredResources" / f.name)
    ecrire(d / "report.json", {
        "$schema": f"{SCHEMA}/item/report/definition/report/3.0.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "CY24SU10", "reportVersionAtImport": {"visual": "1.8.95", "report": "2.0.95", "page": "1.3.95"},
                          "type": "SharedResources"},
            "customTheme": {"name": "FireWatch.json", "reportVersionAtImport": {"visual": "1.8.95", "report": "2.0.95", "page": "1.3.95"},
                            "type": "RegisteredResources"}},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": "FireWatch.json", "path": "FireWatch.json", "type": "CustomTheme"}]
                      + [{"name": f.name, "path": f.name, "type": "Image"} for f in fonds]}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized",
                     "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                     "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
    pages = toutes_les_pages()
    ecrire(d / "pages" / "pages.json", {
        "$schema": f"{SCHEMA}/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [p.id for p in pages], "activePageName": pages[0].id})
    for p in pages:
        dp = d / "pages" / p.id
        ecrire(dp / "page.json", {"$schema": f"{SCHEMA}/item/report/definition/page/2.0.0/schema.json",
                                  "name": p.id, "displayName": getattr(p, "onglet", p.titre), "displayOption": "FitToPage",
                                  "height": 720, "width": 1280,
                                  **({"visibility": "HiddenInViewMode"} if getattr(p, "masquee", False) else {})})
        for v in p.visuels:
            ecrire(dp / "visuals" / v["name"] / "visual.json", v)
    return pages


def ecrire_dir(p):
    p.mkdir(parents=True, exist_ok=True)
    return p


def selection(visuel):
    """Valeurs enregistrées dans un sélecteur ; « Tout » s'il n'y en a pas."""
    filtres = [o["properties"]["filter"]["filter"]["Where"] for o in visuel["visual"].get("objects", {}).get("general", [])
               if "filter" in o.get("properties", {})]
    valeurs = re.findall(r'"Value": "((?:[^"\\\\]|\\\\.)*)"', json.dumps(filtres, ensure_ascii=False))
    return ", ".join(valeurs) or "Tout"


def controler():
    """Compare les sélecteurs du rapport enregistré aux valeurs voulues ici. À lancer avant de publier : Power BI Desktop
    enregistre la dernière sélection faite à l'écran, et le rapport en ligne s'ouvrirait alors filtré."""
    ecarts = 0
    for p in toutes_les_pages():
        for v in p.visuels:
            if v.get("visual", {}).get("visualType") != "slicer":
                continue
            fichier = RAPPORT / "definition" / "pages" / p.id / "visuals" / v["name"] / "visual.json"
            voulu, lu = selection(v), selection(json.loads(fichier.read_text(encoding="utf-8-sig")))
            colonne = v["visual"]["query"]["queryState"]["Values"]["projections"][0]["queryRef"]
            ecarts += voulu != lu
            print(f"{'ÉCART' if voulu != lu else 'ok':6}{p.titre:28}{colonne:28}{lu}" + (f"   (voulu : {voulu})" if voulu != lu else ""))
    print(f"{ecarts} écart(s)" + (" : relancer le générateur sans option, puis republier" if ecarts else ""))
    return ecarts


def main():
    mesures_coordonnees()
    generer_modele()
    pages = generer_rapport()
    ecrire(SORTIE / f"{NOM}.pbip", {
        "$schema": f"{SCHEMA}/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
        "artifacts": [{"report": {"path": f"{NOM}.Report"}}], "settings": {"enableAutoRecovery": True}})
    ecrire(SORTIE / ".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")
    print(f"{len(TABLES) + 1} tables, {len(MESURES)} mesures, {len(pages)} pages, "
          f"{sum(len(p.visuels) for p in pages)} visuels -> {SORTIE}")


if __name__ == "__main__":
    if "--controler" in sys.argv:
        sys.exit(1 if controler() else 0)
    main()
