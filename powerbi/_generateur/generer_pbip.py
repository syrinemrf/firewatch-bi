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
COULEUR_CLASSE = {"très faible": "#F3D9C4", "faible": "#E8A56F", "modéré": "#D46F33",
                  "élevé": "#99301F", "très élevé": "#6B1A12"}
ACCENT, EAU, NEUTRE, TEXTE, FOND = "#B4441B", "#3B7E8C", "#8A9199", "#2B2B2B", "#F6F3EF"
VERT, ORANGE, ROUGE = "#2E7D5B", "#C77700", "#B3261E"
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

# Chaque table : schéma, vue, colonnes [(nom, type, options)], étapes M ajoutées, colonnes ajoutées
TABLES = {
    "Dates": dict(schema="dwh", vue="d_date", cols=[
        ("date_jour", "date", dict(isKey=True)), ("annee", "int", dict(fmt="0")),
        ("trimestre", "int", {}), ("mois", "int", {}), ("nom_mois", "txt", dict(sortBy="mois")),
        ("jour_mois", "int", {}),
    ], filtre='each [date_jour] <= Date.AddDays(Date.From(DateTimeZone.UtcNow()), 20)',
        ajouts=[("jour", "txt", 'each Date.ToText([date_jour], "ddd dd/MM/yy", "fr-FR")', dict(sortBy="date_jour")),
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
        ("flux_origine", "txt", {}),
    ], ajouts=[("moment", "txt", 'each if [jour_nuit] = "N" then "Nuit" else "Jour"', {})]),
    "JourZone": dict(schema="dwh", vue="v_jour_zone", cols=[
        ("date_jour", "date", {}), ("zone_code", "txt", {}), ("statut_meteo", "txt", {}),
        ("tmax_c", "num", dict(fmt="0.0")), ("humidite_min_pct", "num", dict(fmt="0")),
        ("pluie_mm", "num", dict(fmt="0.0")), ("vent_max_kmh", "num", dict(fmt="0")),
        ("vent_secteur", "txt", {}), ("score_vigilance", "int", {}), ("vpd_hpa", "num", dict(fmt="0.0")),
        ("indice_hdw", "num", dict(fmt="0")), ("jours_secs_consecutifs", "int", {}),
        ("probabilite_feu", "num", dict(fmt="0.0%")), ("classe_danger", "txt", dict(sortBy="ordre_classe")),
        ("facteur_principal", "txt", {}), ("nb_detections", "int", {}), ("frp_total_mw", "num", dict(fmt="#,0")),
        ("jour_avec_feu", "bool", {}),
    ], ajouts=[("ordre_classe", "int", 'each List.PositionOf({"très faible","faible","modéré","élevé","très élevé"}, [classe_danger])', dict(hidden=True))]),
    "Fiabilite": dict(schema="dwh", vue="v_idf_fiabilite", cols=[
        ("annee", "int", dict(fmt="0")), ("classe_danger", "txt", dict(sortBy="ordre_classe")),
        ("zone_jours", "int", {}), ("probabilite_annoncee", "num", dict(fmt="0.0%")),
        ("frequence_observee", "num", dict(fmt="0.0%")), ("detections", "num", dict(fmt="#,0")),
    ], ajouts=[("ordre_classe", "int", 'each List.PositionOf({"très faible","faible","modéré","élevé","très élevé"}, [classe_danger])', dict(hidden=True))]),
    "Simulations": dict(schema="dwh", vue="v_simulation_resume", cols=[
        ("execution_code", "txt", {}), ("scenario_code", "txt", {}), ("scenario_libelle", "txt", {}),
        ("zone_depart", "txt", {}), ("date_ref", "date", {}), ("nb_detections_depart", "int", {}),
        ("surface_finale_ha", "num", dict(fmt="#,0")), ("facteur_croissance_final", "num", dict(fmt="0.0")),
        ("distance_max_km", "num", dict(fmt="0.0")), ("perimetre_km", "num", dict(fmt="0.0")),
        ("jour_extinction", "int", {}),
    ], ajouts=[("depart", "txt", 'each Date.ToText([date_ref], "dd/MM/yyyy") & " · " & [zone_depart]', {})]),
    "SimulationPas": dict(schema="dwh", vue="v_simulation_pas", cols=[
        ("execution_code", "txt", {}), ("indice_pas", "int", {}), ("date_pas", "date", {}),
        ("surface_simulee_ha", "num", dict(fmt="#,0")), ("increment_ha", "num", dict(fmt="#,0")),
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
    ]),
    "Rejets": dict(schema="ops", vue="rejet", cols=[
        ("rejet_id", "int", {}), ("lot_id", "int", {}), ("job", "txt", {}), ("cible", "txt", {}),
        ("cause", "txt", {}), ("rejete_le", "dt", {}),
    ]),
    "Controles": dict(schema="dwh", vue="v_controle_qualite", cols=[
        ("controle", "txt", {}), ("execute_le", "dt", {}), ("ecarts", "int", {}),
        ("total", "int", dict(fmt="#,0")), ("statut", "txt", {}),
    ]),
    "QualiteDetections": dict(schema="dwh", vue="v_qualite_detection", cols=[
        ("type_libelle", "txt", {}), ("confiance_niveau", "txt", {}), ("est_dans_pays", "bool", {}),
        ("nb_detections", "int", dict(fmt="#,0")), ("nb_retenues", "int", dict(fmt="#,0")),
    ]),
}

RELATIONS = [
    ("Detections", "date_jour", "Dates", "date_jour"),
    ("Detections", "zone_code", "Zones", "zone_code"),
    ("JourZone", "date_jour", "Dates", "date_jour"),
    ("JourZone", "zone_code", "Zones", "zone_code"),
    ("SimulationPas", "execution_code", "Simulations", "execution_code"),
    ("SimulationShap", "execution_code", "Simulations", "execution_code"),
]

# Les heures sont stockées en UTC : on les convertit en heure de Tunis (UTC+1, sans heure d'été).
CONV_HEURE = ('each if _ = null then null else if Value.Is(_, type datetimezone) '
              'then DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(_, 1)) '
              'else DateTime.From(_) + #duration(0, 1, 0, 0)')


def requete_m(nom, t):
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
    ("0. Repères", "Date de référence", "MIN([Aujourd'hui (Tunis)], [Dernière date disponible])", "dd/mm/yyyy",
     "Aujourd'hui, ou le dernier jour disponible si les données sont en retard."),

    ("1. Danger", "Probabilité de feu (réf.)",
     "VAR d = [Date de référence]\nRETURN CALCULATE(MAX(JourZone[probabilite_feu]), REMOVEFILTERS(Dates), JourZone[date_jour] = d)",
     "0%", "Probabilité de feu le jour de référence (maximum des zones filtrées)."),
    ("1. Danger", "Classe de danger (réf.)",
     "VAR p = [Probabilité de feu (réf.)]\nRETURN IF(ISBLANK(p), BLANK(), " + CLASSE_DE.format(p="p") + ")",
     None, "Classe IDF correspondant à la probabilité du jour de référence."),
    ("1. Danger", "Facteur principal (réf.)",
     "VAR d = [Date de référence]\nVAR t = CALCULATETABLE(JourZone, REMOVEFILTERS(Dates), JourZone[date_jour] = d)\n"
     "RETURN MAXX(TOPN(1, t, JourZone[probabilite_feu], DESC), JourZone[facteur_principal])",
     None, "Facteur météo qui pèse le plus sur le danger du jour."),
    ("1. Danger", "Météo (réf.)",
     "VAR d = [Date de référence]\nVAR t = CALCULATETABLE(JourZone, REMOVEFILTERS(Dates), JourZone[date_jour] = d)\n"
     "VAR r = TOPN(1, t, JourZone[probabilite_feu], DESC)\n"
     "RETURN IF(COUNTROWS(t) = 0, BLANK(),\n"
     "    FORMAT(MAXX(r, JourZone[tmax_c]), \"0\") & \" °C · humidité \" & FORMAT(MAXX(r, JourZone[humidite_min_pct]), \"0\") & \" % · vent \"\n"
     "    & FORMAT(MAXX(r, JourZone[vent_max_kmh]), \"0\") & \" km/h \" & MAXX(r, JourZone[vent_secteur]))",
     None, "Conditions météo du jour de référence."),
    ("1. Danger", "Couleur classe (réf.)",
     "SWITCH([Classe de danger (réf.)]" + "".join(f', "{k}", "{v}"' for k, v in COULEUR_CLASSE.items()) + ', "#FFFFFF")',
     None, "Couleur de fond associée à la classe de danger."),
    ("1. Danger", "Couleur texte classe (réf.)",
     'IF([Classe de danger (réf.)] IN {"élevé", "très élevé", "modéré"}, "#FFFFFF", "#2B2B2B")', None,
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
     "RETURN IF(HASONEVALUE(Dates[date_jour]) && d >= r - 7, MAX(JourZone[probabilite_feu]))",
     "0%", "Probabilité de feu sur la semaine écoulée et les jours de prévision."),
    ("1. Danger", "Probabilité (prévision)",
     "VAR d = MAX(Dates[date_jour])\nRETURN IF(HASONEVALUE(Dates[date_jour]) && d >= [Date de référence], MAX(JourZone[probabilite_feu]))",
     "0%", "Probabilité de feu à partir du jour de référence."),
    ("1. Danger", "Couleur probabilité (prévision)",
     "VAR p = [Probabilité (prévision)]\nRETURN IF(ISBLANK(p), BLANK(), SWITCH(" + CLASSE_DE.format(p="p")
     + "".join(f', "{k}", "{v}"' for k, v in COULEUR_CLASSE.items()) + "))",
     None, "Couleur de la cellule dans la grille de prévision."),
    ("1. Danger", "Couleur texte probabilité (prévision)",
     'IF([Probabilité (prévision)] >= 0.15, "#FFFFFF", "#2B2B2B")', None, "Texte lisible sur la grille."),
    ("1. Danger", "Jours-zone en danger élevé",
     "CALCULATE(COUNTROWS(JourZone), JourZone[probabilite_feu] >= 0.3) + 0", "#,0",
     "Nombre de couples jour × zone classés élevé ou très élevé."),
    ("1. Danger", "Probabilité annoncée",
     "DIVIDE(SUMX(Fiabilite, Fiabilite[probabilite_annoncee] * Fiabilite[zone_jours]), SUM(Fiabilite[zone_jours]))",
     "0.0%", "Probabilité moyenne annoncée par l'indice (pondérée par les jours-zone)."),
    ("1. Danger", "Fréquence observée",
     "DIVIDE(SUMX(Fiabilite, Fiabilite[frequence_observee] * Fiabilite[zone_jours]), SUM(Fiabilite[zone_jours]))",
     "0.0%", "Part des jours-zone où un feu a réellement été détecté."),

    ("2. Feux", "Feux détectés", "COUNTROWS(Detections)", "#,0", "Détections satellite retenues (VIIRS)."),
    ("2. Feux", "Puissance radiative totale (MW)", "SUM(Detections[frp_mw])", "#,0", "Somme de la FRP des détections."),
    ("2. Feux", "Part confiance élevée", "DIVIDE(SUM(Detections[est_confiance_elevee]), COUNTROWS(Detections))", "0%",
     "Part des détections de confiance élevée."),
    ("2. Feux", "Jours-zone avec feu", "CALCULATE(COUNTROWS(JourZone), JourZone[jour_avec_feu] = TRUE()) + 0", "#,0",
     "Nombre de couples jour × zone ayant au moins une détection."),
    ("2. Feux", "Feux 24 h",
     "VAR n = [Maintenant (Tunis)]\nRETURN CALCULATE(COUNTROWS(Detections), REMOVEFILTERS(Dates), Detections[observation_utc] >= n - 1) + 0",
     "0", "Détections des dernières 24 heures."),
    ("2. Feux", "Feux 7 jours",
     "VAR n = [Maintenant (Tunis)]\nRETURN CALCULATE(COUNTROWS(Detections), REMOVEFILTERS(Dates), Detections[observation_utc] >= n - 7) + 0",
     "0", "Détections des 7 derniers jours."),
    ("2. Feux", "Dernière détection",
     "CALCULATE(MAX(Detections[observation_utc]), REMOVEFILTERS(Dates))", "dd/mm/yyyy hh:nn",
     "Heure (Tunis) de la détection la plus récente."),
    ("2. Feux", "Feux depuis le 1er janvier",
     "VAR d = [Aujourd'hui (Tunis)]\nRETURN CALCULATE([Feux détectés], REMOVEFILTERS(Dates), Dates[date_jour] >= DATE(YEAR(d), 1, 1), Dates[date_jour] <= d) + 0",
     "#,0", "Détections de l'année en cours jusqu'à aujourd'hui."),
    ("2. Feux", "Feux même période N-1",
     "VAR d = EDATE([Aujourd'hui (Tunis)], -12)\nRETURN CALCULATE([Feux détectés], REMOVEFILTERS(Dates), Dates[date_jour] >= DATE(YEAR(d), 1, 1), Dates[date_jour] <= d) + 0",
     "#,0", "Détections de l'année précédente, du 1er janvier à la même date."),
    ("2. Feux", "Évolution vs N-1",
     "DIVIDE([Feux depuis le 1er janvier] - [Feux même période N-1], [Feux même période N-1])", "+0%;-0%;0%",
     "Écart relatif avec la même période de l'année précédente."),
    ("2. Feux", "Comparaison N-1 (texte)",
     "VAR a = YEAR([Aujourd'hui (Tunis)]) - 1\nVAR e = [Évolution vs N-1]\n"
     "RETURN IF(ISBLANK(e), \"Pas de comparaison possible avec \" & a,\n"
     "    FORMAT(e, \"+0%;-0%;0%\") & \" par rapport à \" & a & \" (\" & FORMAT([Feux même période N-1], \"#,0\") & \" à la même date)\")",
     None, "Phrase de comparaison avec l'année précédente."),

    ("3. Décision", "Heures depuis la mise à jour",
     "VAR m = MAX(Fraicheur[derniere_maj_reussie])\nRETURN IF(ISBLANK(m), BLANK(), DATEDIFF(m, [Maintenant (Tunis)], MINUTE) / 60)",
     "0.0", "Heures écoulées depuis le dernier chargement réussi."),
    ("3. Décision", "État des données",
     "VAR h = [Heures depuis la mise à jour]\nVAR couvre = [Dernière date disponible] >= [Aujourd'hui (Tunis)]\n"
     "RETURN SWITCH(TRUE(), ISBLANK(h), \"Inconnu\", h <= 6 && couvre, \"À jour\", h <= 48, \"En retard\", \"Périmées\")",
     None, "À jour (≤ 6 h et prévision couvrant aujourd'hui), En retard (≤ 48 h), Périmées."),
    ("3. Décision", "Couleur état des données",
     'SWITCH([État des données], "À jour", "#2E7D5B", "En retard", "#C77700", "#B3261E")', None,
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
    ("3. Décision", "Décision du jour",
     "VAR d = [Date de référence]\nVAR n = [Zones en danger élevé]\nVAR f = [Feux 24 h]\n"
     "VAR l1 = IF(n > 0,\n"
     "    \"VIGILANCE RENFORCÉE le \" & FORMAT(d, \"dd/mm\") & \" : \" & n & IF(n > 1, \" zones\", \" zone\") & \" en danger élevé ou très élevé (\" & [Liste des zones en danger élevé] & \"). Prépositionner les moyens et renforcer la surveillance.\",\n"
     "    \"Surveillance normale le \" & FORMAT(d, \"dd/mm\") & \" : aucune zone en danger élevé (probabilité max \" & FORMAT([Probabilité max (réf.)], \"0%\") & \").\")\n"
     "VAR l2 = IF(f > 0,\n"
     "    \" \" & f & IF(f > 1, \" foyers détectés\", \" foyer détecté\") & \" par satellite ces dernières 24 h : vérification sur le terrain.\",\n"
     "    \" Aucun foyer détecté par satellite ces dernières 24 h.\")\n"
     "VAR l3 = IF([État des données] = \"À jour\", \"\", \" Attention : données \" & LOWER([État des données]) & \".\")\n"
     "RETURN l1 & l2 & l3",
     None, "Recommandation du jour pour le décideur."),
    ("3. Décision", "Couleur décision",
     'IF([Zones en danger élevé] > 0, "#99301F", "#2E7D5B")', None, "Rouge si vigilance renforcée, vert sinon."),

    ("4. Scénarios", "Surface simulée (ha)", "AVERAGE(SimulationPas[surface_simulee_ha])", "#,0",
     "Surface brûlée simulée à chaque pas (moyenne si plusieurs départs)."),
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
    ("5. Qualité", "Contrôles non conformes",
     "CALCULATE(COUNTROWS(Controles), Controles[statut] <> \"CONFORME\") + 0", "0",
     "Contrôles croisés Java / SQL en écart."),
    ("5. Qualité", "Détections brutes", "SUM(QualiteDetections[nb_detections])", "#,0", None),
    ("5. Qualité", "Détections retenues", "SUM(QualiteDetections[nb_retenues])", "#,0", None),
    ("5. Qualité", "Part retenue", "DIVIDE([Détections retenues], [Détections brutes])", "0%",
     "Part des détections brutes conservées pour l'analyse."),

    ("1. Danger", "Score Brier IDF",
     "VAR br = 0.0152\nVAR clim = 0.0238\nRETURN 100 * (1 - DIVIDE(br, clim))",
     "0", "Gain de Brier de l'IDF par rapport à la climatologie (%)."),
    ("1. Danger", "AUC IDF", "0.834", "0.000",
     "AUC de l'IDF sur 2026 (fixée : provient de l'évaluation hors échantillon)."),
    ("1. Danger", "AUC Score vigilance", "0.788", "0.000",
     "AUC du score de vigilance sur 2026 (benchmark)."),
    ("1. Danger", "Feux captés par le top 20 %",
     "VAR tot = CALCULATE(COUNTROWS(JourZone), JourZone[jour_avec_feu] = TRUE(), REMOVEFILTERS())\n"
     "VAR top = CALCULATE(COUNTROWS(JourZone), JourZone[jour_avec_feu] = TRUE(), JourZone[probabilite_feu] >= 0.15, REMOVEFILTERS())\n"
     "RETURN DIVIDE(top, tot)", "0%",
     "Part des jours-zone à feu tombant dans les 20 % de jours les plus risqués selon l'IDF."),

    ("2. Feux", "Feux par mois (saisonnalité)", "COUNTROWS(Detections) + 0", "#,0",
     "Comptage par mois pour l'analyse saisonnière."),
    ("2. Feux", "FRP médiane (MW)", "MEDIAN(Detections[frp_mw])", "0.0",
     "Puissance radiative médiane par détection."),
    ("2. Feux", "Part détections nuit",
     "DIVIDE(CALCULATE(COUNTROWS(Detections), Detections[jour_nuit] = \"N\"), COUNTROWS(Detections))", "0%",
     "Part des feux détectés de nuit."),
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
    if MODELE.exists():
        shutil.rmtree(MODELE)
    d = MODELE / "definition"
    ecrire(MODELE / "definition.pbism", {
        "$schema": f"{SCHEMA}/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.0", "settings": {}})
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
    o["dropShadow"] = [{"properties": {"show": lit(ombre), "color": couleur("#00000020"),
                                       "position": lit("Outer"), "preset": lit("BottomRight"),
                                       "transparency": lit(70)}}]
    o["padding"] = [{"properties": {"top": lit(8), "bottom": lit(8), "left": lit(12), "right": lit(12)}}]
    return o


class Page:
    def __init__(self, nom, titre, sous_titre):
        self.nom = nom
        self.id = ident("page", nom)
        self.titre = titre
        self.visuels = []
        self.forme("hdr_bar", 0, 0, 1280, 56, ACCENT)
        self.texte(f"{titre}", 16, 8, 900, 32, taille=18, gras=True, couleur_t="#FFFFFF")
        self.texte(sous_titre, 16, 36, 1000, 20, taille=10, couleur_t="#FFFFFF99")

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
                "border": [{"properties": {"show": lit(False)}}]})

    def carte(self, cle, mesure, titre, x, y, w=200, h=96, taille=24, couleur_v=None, fond=None, couleur_fond_mesure=None,
              couleur_texte_mesure=None, retour=False, accent_gauche=None):
        labels = {"fontSize": lit(taille), "color": couleur(couleur_v or TEXTE),
                  "fontFamily": lit("Segoe UI Semibold")}
        if couleur_texte_mesure:
            labels["color"] = couleur_mesure(couleur_texte_mesure)
        if retour:
            labels["wordWrap"] = lit(True)
            labels["fontFamily"] = lit("Segoe UI")
        objets = {"labels": [{"properties": labels}],
                  "categoryLabels": [{"properties": {"show": lit(False)}}]}
        vco = conteneur(titre, fond, ombre=True)
        if couleur_fond_mesure:
            vco["background"] = [{"properties": {"show": lit(True), "color": couleur_mesure(couleur_fond_mesure),
                                                 "transparency": lit(0)}}]
        return self.ajouter(cle, x, y, w, h, {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [projection(mesure)]}}},
            "objects": objets}, vco=vco)

    def segment(self, cle, colonne, titre, x, y, w=220, h=64, liste=False, unique=False, defaut=None):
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
                    "Values": [[{"Literal": {"Value": "'" + defaut.replace("'", "''") + "'"}}]]}}}]}}}}]
        return self.ajouter(cle, x, y, w, h, {
            "visualType": "slicer",
            "query": {"queryState": {"Values": {"projections": [projection(colonne, active=True)]}}},
            "objects": objets}, vco=conteneur(titre))

    def graphique(self, cle, type_v, x, y, w, h, titre, categorie, valeurs, serie=None, tri=None,
                  sous_titre=None, objets=None, noms=None, ref_line=None):
        noms = noms or {}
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
                                           "fontSize": lit(9), "fontColor": couleur(NEUTRE)}}],
                "categoryAxis": [{"properties": {"show": lit(True), "fontSize": lit(9),
                                                 "fontColor": couleur(NEUTRE), "gridlineShow": lit(False)}}],
                "valueAxis": [{"properties": {"show": lit(True), "fontSize": lit(9),
                                              "fontColor": couleur(NEUTRE), "gridlineShow": lit(True),
                                              "gridlineStyle": lit(1), "gridlineColor": couleur(GRILLE)}}],
                "lineStyles": [{"properties": {"strokeWidth": lit(3), "showMarker": lit(True),
                                               "markerSize": lit(4)}}],
            }
        elif type_v in ("clusteredColumnChart", "clusteredBarChart", "stackedColumnChart"):
            obj_defaut = {
                "legend": [{"properties": {"show": lit(bool(serie)), "position": lit("Bottom"),
                                           "fontSize": lit(9), "fontColor": couleur(NEUTRE)}}],
                "categoryAxis": [{"properties": {"show": lit(True), "fontSize": lit(9),
                                                 "fontColor": couleur(NEUTRE)}}],
                "valueAxis": [{"properties": {"show": lit(True), "fontSize": lit(9),
                                              "fontColor": couleur(NEUTRE), "gridlineShow": lit(True),
                                              "gridlineStyle": lit(1), "gridlineColor": couleur(GRILLE)}}],
                "labels": [{"properties": {"show": lit(True), "fontSize": lit(8),
                                           "color": couleur(GRIS_DOUX)}}],
            }
        if ref_line is not None:
            val, label, col = ref_line
            obj_defaut.setdefault("referenceLine", []).append(
                {"properties": {"show": lit(True), "value": lit(val), "lineColor": couleur(col),
                                "transparency": lit(30), "style": lit(1),
                                "labelText": lit(label), "fontSize": lit(9), "horizontalPosition": lit("Left"),
                                "fontColor": couleur(col)}})
        obj_defaut.update(objets or {})
        visual = {"visualType": type_v, "query": query, "objects": obj_defaut}
        return self.ajouter(cle, x, y, w, h, visual, vco=conteneur(titre, sous_titre=sous_titre))

    def tableau(self, cle, x, y, w, h, titre, colonnes, noms=None, tri=None, formats=None, sous_titre=None,
                type_v="tableEx", lignes=None, colonnes_mat=None):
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
        objets = {"grid": [{"properties": {"textSize": lit(10), "gridVertical": lit(False),
                                          "gridHorizontal": lit(True), "gridHorizontalColor": couleur(GRILLE),
                                          "rowPadding": lit(4), "outlineWeight": lit(0)}}],
                  "columnHeaders": [{"properties": {"fontSize": lit(10), "bold": lit(True),
                                                    "fontColor": couleur(TEXTE), "backColor": couleur("#F5F2ED"),
                                                    "outline": lit("None")}}],
                  "total": [{"properties": {"show": lit(False)}}]}
        if formats:
            objets["values"] = formats
        if type_v == "pivotTable":
            objets["subTotals"] = [{"properties": {"rowSubtotals": lit(False), "columnSubtotals": lit(False)}}]
        return self.ajouter(cle, x, y, w, h, {"visualType": type_v, "query": query, "objects": objets},
                            vco=conteneur(titre, sous_titre=sous_titre))

    def bandeau(self, y=64):
        """Bandeau d'état des données (couleur selon la fraîcheur)."""
        self.carte("bandeau", "[Message état des données]", None, 16, y, 1248, 36, taille=10,
                   couleur_v="#FFFFFF", couleur_fond_mesure="[Couleur état des données]", retour=True)


def format_cellule(colonne, fond, texte):
    """Mise en forme conditionnelle d'une colonne (fond + texte) par des mesures de couleur."""
    return {"properties": {"backColor": couleur_mesure(fond), "fontColor": couleur_mesure(texte)},
            "selector": {"metadata": qref(colonne)}}


def page_synthese():
    p = Page("synthese", "Synthèse décisionnelle", "Situation du jour et recommandation · nord de la Tunisie")
    p.bandeau()
    p.carte("decision", "[Décision du jour]", "Recommandation du jour", 16, 108, 1248, 80, taille=12,
            couleur_v="#FFFFFF", couleur_fond_mesure="[Couleur décision]", retour=True)
    y = 198
    p.carte("k_zones", "[Zones en danger élevé]", "Zones en danger", 16, y, 200, 88, taille=28, couleur_v=ACCENT)
    p.carte("k_proba", "[Probabilité max (réf.)]", "Probabilité max", 228, y, 200, 88, taille=28)
    p.carte("k_24h", "[Feux 24 h]", "Foyers 24 h", 440, y, 200, 88, taille=28, couleur_v=ACCENT)
    p.carte("k_7j", "[Feux 7 jours]", "Foyers 7 jours", 652, y, 200, 88, taille=28)
    p.carte("k_annee", "[Feux depuis le 1er janvier]", "Feux depuis le 1er janv.", 864, y, 200, 88, taille=22)
    p.carte("k_evol", "[Évolution vs N-1]", "Évolution vs N-1", 1076, y, 188, 88, taille=22)
    fond = [format_cellule("[Classe de danger (réf.)]", "[Couleur classe (réf.)]", "[Couleur texte classe (réf.)]")]
    p.tableau("zones", 16, 296, 620, 416, "Danger par zone au jour de référence",
              ["Zones.zone", "[Classe de danger (réf.)]", "[Probabilité de feu (réf.)]", "[Facteur principal (réf.)]",
               "[Météo (réf.)]", "[Feux 7 jours]"],
              noms={"Zones.zone": "Zone", "[Classe de danger (réf.)]": "Danger", "[Probabilité de feu (réf.)]": "Prob.",
                    "[Facteur principal (réf.)]": "Facteur", "[Météo (réf.)]": "Météo",
                    "[Feux 7 jours]": "7 j"},
              tri=("[Probabilité de feu (réf.)]", "Descending"), formats=fond,
              sous_titre="IDF : très faible < 5 %, faible, modéré ≥ 15 %, élevé ≥ 30 %, très élevé ≥ 50 %")
    p.graphique("tendance", "lineChart", 648, 296, 616, 416, "Probabilité de feu · J-7 à J+7",
                "Dates.date_jour", ["[Probabilité (J-7 à J+7)]"], serie="Zones.zone",
                noms={"Dates.date_jour": "Jour", "[Probabilité (J-7 à J+7)]": "Probabilité", "Zones.zone": "Zone"},
                sous_titre="Au-delà de 30 %, la zone passe en danger élevé",
                ref_line=(0.3, "Seuil danger élevé 30 %", ROUGE))
    return p


def page_prevision():
    p = Page("prevision", "Prévision du danger", "Probabilité de feu par zone pour les prochains jours · fiabilité de l'indice")
    p.bandeau()
    fond = [format_cellule("[Probabilité (prévision)]", "[Couleur probabilité (prévision)]",
                           "[Couleur texte probabilité (prévision)]")]
    p.tableau("grille", 16, 108, 1248, 230, "Grille de prévision · probabilité de feu par zone et par jour",
              ["[Probabilité (prévision)]"], type_v="pivotTable", lignes=["Zones.zone"], colonnes_mat=["Dates.jour"],
              noms={"Zones.zone": "Zone", "Dates.jour": "Jour", "[Probabilité (prévision)]": "Prob."},
              formats=fond, sous_titre="Plus la cellule est foncée, plus le danger est élevé")
    p.carte("k_dang_elev", "[Jours-zone en danger élevé]", "Jours-zone en danger élevé", 16, 348, 300, 80, taille=28, couleur_v=ACCENT)
    p.carte("k_meteo_ref", "[Météo (réf.)]", "Météo du jour de référence", 328, 348, 400, 80, taille=11, retour=True)
    p.carte("k_facteur", "[Facteur principal (réf.)]", "Facteur dominant", 740, 348, 240, 80, taille=16)
    p.graphique("fiab", "clusteredColumnChart", 16, 438, 400, 274,
                "Calibration · annoncé vs observé",
                "Fiabilite.classe_danger", ["[Probabilité annoncée]", "[Fréquence observée]"],
                noms={"Fiabilite.classe_danger": "Classe de danger"},
                sous_titre="Barres proches = indice bien calibré")
    p.carte("k_auc_idf", "[AUC IDF]", "AUC de l'IDF (2026)", 428, 438, 200, 72, taille=24, couleur_v=ACCENT)
    p.carte("k_auc_score", "[AUC Score vigilance]", "AUC score vigilance", 428, 518, 200, 72, taille=24, couleur_v=NEUTRE)
    p.carte("k_brier", "[Score Brier IDF]", "Gain de Brier vs climat.", 640, 438, 200, 72, taille=24, couleur_v=VERT,
            fond="#F0F8F0")
    p.carte("k_top20", "[Feux captés par le top 20 %]", "Top 20 % jours → % feux", 640, 518, 200, 72, taille=24,
            couleur_v=ACCENT)
    p.tableau("meteo", 852, 438, 412, 274, "Météo par zone au jour de référence",
              ["Zones.zone", "[Classe de danger (réf.)]", "[Météo (réf.)]", "[Facteur principal (réf.)]"],
              noms={"Zones.zone": "Zone", "[Classe de danger (réf.)]": "Danger", "[Météo (réf.)]": "Météo",
                    "[Facteur principal (réf.)]": "Facteur"},
              tri=("[Probabilité de feu (réf.)]", "Descending"),
              formats=[format_cellule("[Classe de danger (réf.)]", "[Couleur classe (réf.)]", "[Couleur texte classe (réf.)]")])
    return p


def page_activite():
    p = Page("activite", "Activité des feux", "Détections VIIRS retenues · volume, saisonnalité et localisation")
    p.segment("s_annee", "Dates.annee", "Année", 16, 64, 180, 56)
    p.segment("s_zone", "Zones.zone", "Zone", 208, 64, 220, 56)
    y = 64
    p.carte("k_feux", "[Feux détectés]", "Feux détectés", 440, y, 150, 56, taille=20, couleur_v=ACCENT)
    p.carte("k_frp", "[Puissance radiative totale (MW)]", "FRP totale (MW)", 598, y, 150, 56, taille=20)
    p.carte("k_conf", "[Part confiance élevée]", "Confiance élevée", 756, y, 150, 56, taille=20)
    p.carte("k_nuit", "[Part détections nuit]", "Feux de nuit", 914, y, 150, 56, taille=20)
    p.carte("k_jz", "[Jours-zone avec feu]", "Jours-zone", 1072, y, 192, 56, taille=20)
    p.graphique("mois", "clusteredColumnChart", 16, 130, 760, 280, "Feux détectés par mois",
                "Dates.nom_mois", ["[Feux détectés]"], serie="Dates.annee",
                noms={"Dates.nom_mois": "Mois", "Dates.annee": "Année"},
                sous_titre="La saison des feux culmine en juillet-août")
    p.graphique("zones", "clusteredBarChart", 788, 130, 476, 280, "Répartition par zone", "Zones.zone",
                ["[Feux détectés]"], tri=("[Feux détectés]", "Descending"), noms={"Zones.zone": "Zone"})
    p.ajouter("carte", 16, 422, 760, 290, {
        "visualType": "scatterChart",
        "query": {"queryState": {
            "Category": {"projections": [projection("Detections.detection_key", "Détection", active=True)]},
            "Series": {"projections": [projection("Zones.zone", "Zone")]},
            "X": {"projections": [projection("[Longitude (point)]", "Longitude")]},
            "Y": {"projections": [projection("[Latitude (point)]", "Latitude")]},
            "Size": {"projections": [projection("[Puissance radiative totale (MW)]", "FRP (MW)")]}}},
        "objects": {
            "legend": [{"properties": {"show": lit(True), "position": lit("Right"), "fontSize": lit(9)}}],
            "categoryAxis": [{"properties": {"show": lit(True), "fontSize": lit(9),
                                             "fontColor": couleur(NEUTRE)}}],
            "valueAxis": [{"properties": {"show": lit(True), "fontSize": lit(9),
                                          "fontColor": couleur(NEUTRE)}}],
        }}, vco=conteneur("Localisation des détections",
                          sous_titre="Taille : puissance radiative · Couleur : zone"))
    p.graphique("type", "clusteredBarChart", 788, 422, 476, 290, "Par type et moment",
                "Detections.type_libelle", ["[Feux détectés]"], serie="Detections.moment",
                noms={"Detections.type_libelle": "Type", "Detections.moment": "Moment"},
                tri=("[Feux détectés]", "Descending"))
    return p


def page_scenarios():
    p = Page("scenarios", "Scénarios de propagation", "Surface brûlée simulée selon 5 scénarios météo · départs de feu réels")
    p.segment("s_depart", "Simulations.depart", "Départ de feu simulé", 16, 64, 300, 56, unique=True, defaut=DEPART_DEFAUT)
    p.carte("k_pire", "[Scénario le plus défavorable]", "Pire scénario", 328, 64, 400, 56, taille=13,
            couleur_v=ACCENT, retour=True)
    p.carte("k_ecart", "[Écart entre scénarios]", "Écart pire / meilleur", 740, 64, 220, 56, taille=20)
    p.carte("k_dist", "[Distance max (km)]", "Portée du front (km)", 972, 64, 292, 56, taille=20)
    p.graphique("courbe", "lineChart", 16, 130, 760, 280, "Surface brûlée simulée jour après jour",
                "SimulationPas.indice_pas", ["[Surface simulée (ha)]"], serie="Simulations.scenario_libelle",
                noms={"SimulationPas.indice_pas": "Jour", "Simulations.scenario_libelle": "Scénario"})
    p.tableau("resume", 788, 130, 476, 280, "Résultats par scénario",
              ["Simulations.scenario_libelle", "[Surface finale (ha)]", "[Facteur de croissance]", "[Distance max (km)]"],
              noms={"Simulations.scenario_libelle": "Scénario", "[Surface finale (ha)]": "Surface (ha)",
                    "[Facteur de croissance]": "× initiale", "[Distance max (km)]": "Portée (km)"},
              tri=("[Surface finale (ha)]", "Descending"))
    p.graphique("shap", "clusteredBarChart", 16, 422, 1248, 290,
                "Facteurs d'influence : effet SHAP de chaque variable météo sur la surface",
                "SimulationShap.libelle", ["[Effet de la variable (ha)]"], serie="Simulations.scenario_libelle",
                noms={"SimulationShap.libelle": "Variable", "Simulations.scenario_libelle": "Scénario"},
                sous_titre="Positif = aggrave le feu · Négatif = le limite")
    return p


def page_qualite():
    p = Page("qualite", "Qualité des données", "Fraîcheur, rejets et contrôles croisés de la chaîne ETL")
    p.bandeau()
    y = 108
    p.carte("k_maj", "[Dernière mise à jour]", "Dernière MAJ", 16, y, 200, 80, taille=14)
    p.carte("k_heures", "[Heures depuis la mise à jour]", "Heures depuis MAJ", 228, y, 200, 80, taille=22)
    p.carte("k_echec", "[Lots en échec]", "Lots en échec", 440, y, 200, 80, taille=22)
    p.carte("k_rejet", "[Taux de rejet]", "Taux de rejet", 652, y, 200, 80, taille=22)
    p.carte("k_part", "[Part retenue]", "Détections retenues", 864, y, 200, 80, taille=22)
    p.carte("k_ctrl", "[Contrôles non conformes]", "Ctrl non conformes", 1076, y, 188, 80, taille=22)
    p.tableau("controles", 16, 198, 620, 160, "Contrôles croisés (Java / SQL)",
              ["Controles.controle", "Controles.statut", "Controles.ecarts", "Controles.total", "Controles.execute_le"],
              noms={"Controles.controle": "Contrôle", "Controles.statut": "Statut", "Controles.ecarts": "Écarts",
                    "Controles.total": "Lignes", "Controles.execute_le": "Exécuté le"})
    p.graphique("causes", "clusteredBarChart", 648, 198, 616, 160, "Rejets par cause", "Rejets.cause",
                ["[Rejets]"], tri=("[Rejets]", "Descending"), noms={"Rejets.cause": "Cause"})
    p.tableau("detections", 16, 370, 620, 342, "Filtrage des détections brutes",
              ["QualiteDetections.type_libelle", "QualiteDetections.confiance_niveau", "QualiteDetections.est_dans_pays",
               "[Détections brutes]", "[Détections retenues]"],
              noms={"QualiteDetections.type_libelle": "Type", "QualiteDetections.confiance_niveau": "Confiance",
                    "QualiteDetections.est_dans_pays": "En Tunisie"},
              tri=("[Détections brutes]", "Descending"))
    p.tableau("lots", 648, 370, 616, 342, "Derniers lots de chargement",
              ["Lots.debut", "Lots.job", "Lots.flux", "Lots.statut", "[Lignes lues]", "[Lignes chargées]", "[Lignes rejetées]"],
              noms={"Lots.debut": "Début", "Lots.job": "Job", "Lots.flux": "Flux", "Lots.statut": "Statut"},
              tri=("Lots.debut", "Descending"))
    return p


THEME = {
    "name": "FireWatch",
    "dataColors": ["#B4441B", "#3B7E8C", "#F2A600", "#6B8E23", "#8E5EA2", "#5A6B7B",
                   "#EE7FAC", "#257DE0", "#00B894", "#99301F"],
    "foreground": TEXTE, "background": "#FFFFFF", "tableAccent": ACCENT,
    "good": "#2E7D5B", "neutral": "#C77700", "bad": "#B3261E",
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
             "items": [{"name": "FireWatch.json", "path": "FireWatch.json", "type": "CustomTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized",
                     "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                     "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
    pages = [page_synthese(), page_prevision(), page_activite(), page_scenarios(), page_qualite()]
    ecrire(d / "pages" / "pages.json", {
        "$schema": f"{SCHEMA}/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [p.id for p in pages], "activePageName": pages[0].id})
    for p in pages:
        dp = d / "pages" / p.id
        ecrire(dp / "page.json", {"$schema": f"{SCHEMA}/item/report/definition/page/2.0.0/schema.json",
                                  "name": p.id, "displayName": p.titre, "displayOption": "FitToPage",
                                  "height": 720, "width": 1280})
        for v in p.visuels:
            ecrire(dp / "visuals" / v["name"] / "visual.json", v)
    return pages


def ecrire_dir(p):
    p.mkdir(parents=True, exist_ok=True)
    return p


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
    main()
