"""Recalcule les prévisions reconstituées avec le tri des détections disponible en direct.

Problème corrigé : l'activité récente (feu la veille, jours avec feu sur 7 jours) des prévisions reconstituées utilisait
la colonne « type » des archives NASA. Le flux temps réel ne la fournit pas : elle n'était pas connue à l'émission.

Règle appliquée, pour une prévision émise le jour E :
  - activité : détections situées en Tunisie jusqu'à E - 1, toutes traitées comme « type non renseigné » (type 9) ;
  - tri : règle R9 de la chaîne (FireRoutines.typeAvecR9), c'est-à-dire exclusion à moins de 1 km d'une source fixe connue ;
  - source fixe connue : vue au moins 10 jours distincts dans les archives typées datant d'au moins DELAI jours avant E
    (NASA FIRMS : les archives remplacent le temps réel avec environ 5 mois de retard).
Inchangés : coefficients du modèle (recherche/idf_modele.json), météo prévue, seuils, climatologie, observations.

Usage : python recherche/recalculer_previsions.py <url_base> [--fichier] [--ecrire]
  Sans --ecrire : lecture seule, affiche le tableau avant / après.
  Avec --fichier : met à jour data/verification/previsions_idf_reconstituees.csv (à lancer après recherche/etude_idf.py).
  Avec --ecrire : garde les anciennes lignes dans dwh.f_prevision_idf_avant_recalcul puis met à jour dwh.f_prevision_idf.
"""
import json
import math
import sys
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

sys.stdout.reconfigure(encoding="utf-8")
RACINE = Path(__file__).resolve().parent.parent
DELAI = 150
# Tableau approuvé avant remplacement : échéance -> (n, AUC, Brier, gain, biais), prévisions reconstituées de 2026
APPROUVE = {1: (2106, .883, .1219, .146, -.015), 2: (2142, .882, .1220, .142, -.016), 3: (2142, .882, .1226, .138, -.017),
            4: (2142, .879, .1240, .129, -.015), 5: (2106, .879, .1244, .128, -.015), 6: (2142, .872, .1284, .097, -.022),
            7: (2106, .873, .1281, .103, -.021)}
JOUR = pd.Timedelta(days=1)
M = json.load(open(RACINE / "recherche" / "idf_modele.json", encoding="utf-8"))
base = psycopg2.connect(sys.argv[1])


def lire(sql):
    with base.cursor() as k:
        k.execute(sql)
        return pd.DataFrame(k.fetchall(), columns=[c[0] for c in k.description])


det = lire("""SELECT d.date_jour, z.zone_code, f.latitude::float8 AS lat, f.longitude::float8 AS lon, f.type_point, f.type_infere,
                     f.est_dans_pays, f.est_retenue, l.flux
              FROM dwh.f_detection f JOIN dwh.d_date d USING (date_key) JOIN dwh.d_zone z USING (zone_key) JOIN ops.lot l USING (lot_id)""")
det["date_jour"] = pd.to_datetime(det.date_jour)
prev = lire("""SELECT f.prevision_key, d.date_jour AS cible, z.zone_code, f.date_emission AS emis, f.echeance_j AS e, f.origine,
                      f.tmax_c::float8 AS tmax, f.humidite_min_pct::float8 AS hmin, f.probabilite_feu::float8 AS p_avant
               FROM dwh.f_prevision_idf f JOIN dwh.d_date d ON d.date_key = f.date_cible_key JOIN dwh.d_zone z USING (zone_key)
               WHERE f.origine = 'RECONSTITUEE'""")
prev["cible"], prev["emis"] = pd.to_datetime(prev.cible), pd.to_datetime(prev.emis)
obs = lire("""SELECT j.date_jour AS cible, j.zone_code, j.jour_avec_feu::int AS y, c.frequence_feu::float8 AS clim
              FROM dwh.v_jour_zone j JOIN dwh.v_climatologie_feu c ON c.zone_code = j.zone_code AND c.mois = j.mois""")
obs["cible"] = pd.to_datetime(obs.cible)


# ---------------------------------------------------------------- règle R9 (même calcul que la routine Java)
def arrondi3(x):
    return Decimal(repr(x)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)


typees = det[(det.type_point == 2) & ~det.type_infere].sort_values("date_jour")
lieux = defaultdict(list)
for j, la, lo in zip(typees.date_jour, typees.lat, typees.lon):
    lieux[(arrondi3(la), arrondi3(lo))].append((j, la, lo))


def sources(jusqua):
    """Centres des sources fixes connues avec les archives typées datées au plus tard du jour donné."""
    s = []
    for pts in lieux.values():
        vus = [p for p in pts if p[0] <= jusqua]
        if len({p[0] for p in vus}) >= 10:
            s.append((sum(p[1] for p in vus) / len(vus), sum(p[2] for p in vus) / len(vus)))
    return np.array(s).reshape(-1, 2)


def proche(la, lo, s):
    """Vrai pour chaque point situé à moins de 1 km d'une source."""
    if len(s) == 0 or len(la) == 0:
        return np.zeros(len(la), bool)
    dy, dx = la[:, None] - s[None, :, 0], lo[:, None] - s[None, :, 1]
    d = 111.32 * np.sqrt(dy ** 2 + (dx * np.cos(np.radians(la))[:, None]) ** 2)
    return ((np.abs(dy) < 0.02) & (np.abs(dx) < 0.02) & (d <= 1.0)).any(axis=1)


# Contrôle : avec tout l'historique, la règle doit redonner exactement le tri fait par la chaîne sur le flux temps réel
nrt = det[det.flux == "NRT"]
ecart = int((proche(nrt.lat.values, nrt.lon.values, sources(pd.Timestamp.max)) != nrt.type_infere.values.astype(bool)).sum())
print(f"Contrôle de la règle R9 : {ecart} écart(s) avec la chaîne sur {len(nrt)} détections temps réel, {int(nrt.type_infere.sum())} exclues")
assert ecart == 0

pays = det[det.est_dans_pays]
par_jour = {j: (g.lat.values, g.lon.values, g.zone_code.values) for j, g in pays.groupby("date_jour")}


def activite(delai):
    """(émission, zone) -> (feu la veille, jours avec feu sur 7 jours), tels que la chaîne les aurait calculés le jour de l'émission."""
    r, cache = {}, {}
    for E in sorted(prev.emis.unique()):
        E = pd.Timestamp(E)
        lim = E - delai * JOUR
        n = int(np.searchsorted(typees.date_jour.values, np.datetime64(lim), "right"))
        if n not in cache:
            cache[n] = sources(lim)
        s, nb, veille = cache[n], defaultdict(int), set()
        for k in range(1, 8):
            if E - k * JOUR not in par_jour:
                continue
            la, lo, z = par_jour[E - k * JOUR]
            zs = set(z[~proche(la, lo, s)])
            for x in zs:
                nb[x] += 1
            if k == 1:
                veille = zs
        for x in M["zone"]:
            r[(E, x)] = (float(x in veille), float(nb[x]))
    return r


def idf(act):
    a = 2 * math.pi * (prev.cible.dt.dayofyear - 213) / 365.25
    v = np.array([act[c] for c in zip(prev.emis, prev.zone_code)])
    lg = (M["b0"] + prev.zone_code.map(M["zone"]) + prev.zone_code.map(M["cos"]) * np.cos(a) + prev.zone_code.map(M["sin"]) * np.sin(a)
          + M["meteo"]["tmax_c"] * prev.tmax + M["meteo"]["humidite_min_pct"] * prev.hmin
          + M["activite"]["feu_veille"] * v[:, 0] + M["activite"]["jours_feu_7j"] * v[:, 1])
    return (1 / (1 + np.exp(-lg))).round(4)


act = activite(DELAI)
prev["p_apres"] = idf(act)
prev["p_d0"], prev["p_d90"] = idf(activite(1)), idf(activite(90))

# ---------------------------------------------------------------- tableau avant / après, 2026, J+1 à J+7
t = prev.merge(obs, on=["cible", "zone_code"])
t = t[(t.cible.dt.year == 2026) & (t.e >= 1)]


def auc(y, p):
    r = pd.Series(p).rank().values
    n1 = y.sum()
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1))


def mesures(g, col):
    y, p = g.y.values, g[col].values
    b, bc = ((p - y) ** 2).mean(), ((g.clim.values - y) ** 2).mean()
    return auc(y, p), b, 1 - b / bc, p.mean() - y.mean()


print(f"\nPrévisions reconstituées de 2026, J+1 à J+7 : {len(t)} ; probabilité modifiée : {(t.p_avant != t.p_apres).sum()}"
      f" (écart moyen {(t.p_apres - t.p_avant).mean():+.4f}, maximal {(t.p_apres - t.p_avant).abs().max():.3f})")
print("\nÉch.     n | AUC avant après  | Brier avant après   | clim   | gain avant après   | biais avant après")
for e, g in list(t.groupby("e")) + [("1-7", t)]:
    a, b = mesures(g, "p_avant"), mesures(g, "p_apres")
    bc = ((g.clim - g.y) ** 2).mean()
    print(f"J+{e!s:4} {len(g):5} | {a[0]:.3f}  {b[0]:.3f} | {a[1]:.4f}  {b[1]:.4f} | {bc:.4f} | {a[2]:6.1%}  {b[2]:6.1%} | {a[3]:+.1%}  {b[3]:+.1%}")

rng = np.random.default_rng(42)
print("\nIntervalle à 95 % du gain après recalcul (1 000 tirages de journées entières)")
for e in (1, 7):
    g = t[t.e == e]
    s = g.assign(a=(g.p_apres - g.y) ** 2, c=(g.clim - g.y) ** 2).groupby("cible")[["a", "c"]].sum().values
    i = rng.integers(0, len(s), (1000, len(s)))
    q = 1 - s[i, 0].sum(1) / s[i, 1].sum(1)
    print(f"  J+{e} : {np.percentile(q, 2.5):.1%} à {np.percentile(q, 97.5):.1%}")

print("\nCalibration : annoncé / observé par classe")
bornes, noms = [0, .05, .15, .3, .5, 1.01], ["très faible", "faible", "modéré", "élevé", "très élevé"]
for e in (1, 7):
    g = t[t.e == e]
    for nom, col in (("avant", "p_avant"), ("après", "p_apres")):
        c = pd.cut(g[col], bornes, labels=noms, right=False)
        r = g.groupby(c, observed=False).agg(n=("y", "size"), a=(col, "mean"), o=("y", "mean"))
        ece = (r.n * (r.a - r.o).abs()).sum() / r.n.sum()
        print(f"  J+{e} {nom} : " + " ; ".join(f"{k} {x.a:.0%}/{x.o:.0%} (n={x.n:.0f})" for k, x in r.iterrows()) + f" ; écart moyen {ece:.1%}")

print("\nSensibilité du gain au délai de publication des archives")
for e in (1, 7):
    g = t[t.e == e]
    print(f"  J+{e} : sans délai {mesures(g, 'p_d0')[2]:.1%} ; 90 jours {mesures(g, 'p_d90')[2]:.1%} ; {DELAI} jours (retenu) {mesures(g, 'p_apres')[2]:.1%}")

if "--fichier" in sys.argv:        # même contenu que la base, relu par etl/charger_previsions_reconstituees.py
    f = RACINE / "data" / "verification" / "previsions_idf_reconstituees.csv"
    c = pd.read_csv(f, parse_dates=["date_cible", "date_emission"])
    m = c.merge(prev, left_on=["zone_code", "date_cible", "date_emission"], right_on=["zone_code", "cible", "emis"], how="left", validate="1:1")
    assert len(m) == len(c) == len(prev) and m.p_apres.notna().all()
    v = [act[k] for k in zip(m.emis, m.zone_code)]
    c["feu_veille"], c["jours_feu_7j"], c["probabilite_feu"] = [x[0] for x in v], [x[1] for x in v], m.p_apres
    c.to_csv(f, index=False, date_format="%Y-%m-%d", lineterminator="\n")
    print("Fichier mis à jour :", f.name, len(c), "lignes")

if "--ecrire" in sys.argv:
    with base.cursor() as k:
        k.execute("""CREATE TABLE dwh.f_prevision_idf_avant_recalcul AS SELECT * FROM dwh.f_prevision_idf WHERE origine = 'RECONSTITUEE'""")
        k.execute("CREATE TEMP TABLE maj (cle bigint PRIMARY KEY, p numeric(5,4)) ON COMMIT DROP")
        execute_values(k, "INSERT INTO maj VALUES %s", [(int(c), float(p)) for c, p in zip(prev.prevision_key, prev.p_apres)], page_size=5000)
        k.execute("""UPDATE dwh.f_prevision_idf f SET probabilite_feu = m.p, probabilite_corrigee = m.p, classe_danger = dwh.fn_classe_danger(m.p),
                            correction_logit = 0 FROM maj m WHERE m.cle = f.prevision_key AND f.origine = 'RECONSTITUEE'""")
        nb = k.rowcount
        print("\nLignes mises à jour :", nb)
        # Vérification avant validation : les mesures relues dans la base doivent être celles du tableau approuvé
        k.execute("""SELECT echeance_j, count(*), round(avg(erreur_quadratique), 4)::float8,
                            round(1 - avg(erreur_quadratique) / avg(erreur_quadratique_climatologie), 3)::float8,
                            round(avg(probabilite_corrigee) - avg(feu_observe), 3)::float8
                     FROM dwh.v_verification_prevision WHERE origine = 'RECONSTITUEE' AND annee = 2026 AND echeance_j >= 1
                     GROUP BY echeance_j ORDER BY echeance_j""")
        lu = k.fetchall()
        k.execute("SELECT (SELECT count(*) FROM dwh.f_prevision_idf_avant_recalcul), (SELECT count(*) FROM dwh.f_prevision_idf WHERE origine = 'OPERATIONNELLE')")
        gardees, direct = k.fetchone()
    aucs = {e: round(mesures(g, "p_apres")[0], 3) for e, g in t.groupby("e")}
    ok = nb == gardees == len(prev) == 49110 and len(lu) == 7
    for e, n, br, gain, biais in lu:
        juste = (n, aucs[e]) == APPROUVE[e][:2] and all(abs(x - y) <= 0.00101 for x, y in zip((br, gain, biais), APPROUVE[e][2:]))
        ok &= juste
        print(f"  J+{e} : n={n} AUC={aucs[e]:.3f} Brier={br:.4f} gain={gain:.1%} biais={biais:+.1%} {'conforme' if juste else 'DIFFÉRENT'}")
    print(f"  anciennes lignes gardées : {gardees} ; prévisions en direct inchangées : {direct}")
    if not ok:
        base.rollback()
        raise SystemExit("Vérification en échec : transaction annulée, rien n'a été modifié")
    base.commit()
    print("Transaction validée")
