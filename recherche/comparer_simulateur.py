"""Compare le simulateur de propagation du rapport Power BI à des feux réels vus par satellite.

RÈGLE FIXÉE AVANT LE PREMIER CALCUL (commit antérieur aux résultats). Tous les feux qui la respectent sont gardés, bons ou mauvais.
  Détections : détections retenues de l'entrepôt (végétation, Tunisie), du 01/01/2024 au 31/12/2026.
  Feu        : détections reliées de proche en proche quand elles sont à moins de 2 km et de 18 h l'une de l'autre.
  Passage    : détections d'un même feu séparées de moins de 2 h (les trois satellites se suivent de près).
  Comparaison: du premier passage (t0) au premier passage suivant situé 6 à 18 h plus tard (t1).
  Sélection  : au moins 10 détections de t0 à t1, dont au moins 3 au passage t1.
Simulateur, tel qu'il est dans le rapport, en mode « Météo du jour » : point de départ = centre du premier passage, zone météo la plus proche,
  vent maximal, humidité minimale, température maximale et secteur du vent du jour de t0 (heure de Tunis), durée = t1 - t0.
  Hors du domaine de validité (combustible à 7,5 % d'eau ou plus), le simulateur ne répond pas : le feu est compté à part.
Mesures
  Direction  : angle entre le cap simulé et le déplacement du centre des détections de t0 à t1, si ce déplacement atteint 0,75 km
               (deux pixels VIIRS) ; sinon la direction n'est pas mesurable. Une direction tirée au hasard donne 90° en moyenne.
  Surface    : surface simulée / surface observée ; observée = mailles de 375 m touchées par une détection de t0 à t1.

RÉSULTAT (01/01/2027, ajouté après le calcul) : 34 feux, 4 hors domaine, 30 comparés, tous par vent inférieur à 20 km/h. Surface surestimée dans
  30 cas sur 30, facteur médian 52 ; écart de direction moyen 80° sur 14 feux mesurables (51 à 109°), soit pas mieux que le hasard.
  Conséquence : le rapport ne dessine plus de contours sous 20 km/h. La version comparée ici est celle d'avant ce blocage.
Limites de la comparaison : heure réelle du départ inconnue, feux visibles seulement au passage des satellites (environ toutes les 12 h) et sans
  nuages, mailles de 375 m, vent maximal du jour pris comme constant, extinction et moyens de lutte non connus.

Usage : python recherche/comparer_simulateur.py <url_base>      Sortie : data/verification/comparaison_simulateur.csv
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import psycopg2
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix

sys.stdout.reconfigure(encoding="utf-8")
SORTIE = Path(__file__).resolve().parent.parent / "data" / "verification" / "comparaison_simulateur.csv"
CAP = {"N": 0, "NE": 45, "E": 90, "SE": 135, "S": 180, "SO": 225, "O": 270, "NO": 315}


def simulateur(vent, humidite, temperature, secteur, duree_h):
    """Mêmes formules que les mesures DAX « Sim … » ; None hors du domaine de validité."""
    m = 2.76 + 0.124 * humidite - 0.0187 * temperature
    if m >= 7.5:
        return None
    v = 0.1 * vent * min(1, 18.35 * m ** -1.495)
    lb = 1 + 8.729 * (1 - math.exp(-0.03 * vent)) ** 2.155
    e = math.sqrt(1 - 1 / lb ** 2)
    a = (v + v * (1 - e) / (1 + e)) / 2
    return dict(vitesse=v, cap=(CAP[secteur] + 180) % 360, surface=math.pi * a * a / lb * duree_h ** 2 * 100)


def main():
    base = psycopg2.connect(sys.argv[1])
    base.set_session(readonly=True)

    def lire(sql):
        with base.cursor() as k:
            k.execute(sql)
            return pd.DataFrame(k.fetchall(), columns=[c[0] for c in k.description])

    d = lire("""SELECT observation_utc AT TIME ZONE 'UTC' AS t, latitude::float8 AS la, longitude::float8 AS lo FROM dwh.v_detection_retenue
                WHERE observation_utc >= '2024-01-01' AND observation_utc < '2027-01-01' ORDER BY observation_utc, detection_key""")
    zones = lire("SELECT zone_code, latitude_meteo::float8 AS la, longitude_meteo::float8 AS lo FROM dwh.d_zone ORDER BY zone_code")
    meteo = lire("""SELECT date_jour, zone_code, vent_max_kmh::float8 AS vent, humidite_min_pct::float8 AS hum, tmax_c::float8 AS temp, vent_secteur
                    FROM dwh.v_danger_jour WHERE date_jour < '2027-01-01'""").set_index(["date_jour", "zone_code"])
    d["h"] = (pd.to_datetime(d.t) - pd.Timestamp("2024-01-01")).dt.total_seconds() / 3600
    d["y"], d["x"] = d.la * 111.32, d.lo * 111.32 * math.cos(math.radians(36.7))
    paires = cKDTree(d[["x", "y"]].values).query_pairs(2.0, output_type="ndarray")
    paires = paires[np.abs(d.h.values[paires[:, 0]] - d.h.values[paires[:, 1]]) <= 18]
    _, d["feu"] = connected_components(coo_matrix((np.ones(len(paires)), (paires[:, 0], paires[:, 1])), shape=(len(d), len(d))), directed=False)

    lignes = []
    for feu, g in d.groupby("feu"):
        g = g.sort_values("h")
        passage = (g.h.diff() > 2).cumsum()
        t0 = g[passage == 0]
        suivants = [p for _, p in g.groupby(passage) if 6 <= p.h.min() - t0.h.min() <= 18]
        if not suivants:
            continue
        t1 = suivants[0]
        tout = g[g.h <= t1.h.max()]
        if len(tout) < 10 or len(t1) < 3:
            continue
        la0, lo0 = t0.la.mean(), t0.lo.mean()
        zone = zones.zone_code[((zones.la - la0) ** 2 + ((zones.lo - lo0) * 0.8) ** 2).idxmin()]
        jour = (pd.Timestamp(t0.t.iloc[0]) + pd.Timedelta(hours=1)).date()
        w = meteo.loc[(jour, zone)]
        duree = t1.h.min() - t0.h.min()
        dx, dy = t1.x.mean() - t0.x.mean(), t1.y.mean() - t0.y.mean()
        mailles = len(set(zip(np.floor(tout.x / 0.375), np.floor(tout.y / 0.375))))
        r = dict(debut_utc=t0.t.iloc[0], zone=zone, latitude=round(la0, 4), longitude=round(lo0, 4), detections=len(tout), duree_h=round(duree, 1),
                 vent=w.vent, humidite=w.hum, temperature=w.temp, secteur=w.vent_secteur, deplacement_km=round(math.hypot(dx, dy), 2),
                 surface_observee_ha=round(mailles * 14.0625), cap_observe=round(math.degrees(math.atan2(dx, dy)) % 360))
        s = simulateur(w.vent, w.hum, w.temp, w.vent_secteur, duree)
        if s:
            r.update(vitesse_simulee_kmh=round(s["vitesse"], 2), cap_simule=s["cap"], surface_simulee_ha=round(s["surface"]),
                     rapport_surface=round(s["surface"] / (mailles * 14.0625), 2))
            if r["deplacement_km"] >= 0.75:
                r["ecart_direction_deg"] = abs((r["cap_observe"] - s["cap"] + 180) % 360 - 180)
        lignes.append(r)
    f = pd.DataFrame(lignes)
    f.to_csv(SORTIE, index=False, lineterminator="\n")
    v = f[f.surface_simulee_ha.notna()]
    print(f"Feux respectant la règle : {len(f)} ; hors du domaine de validité : {len(f) - len(v)} ; comparés : {len(v)}")
    q = v.rapport_surface.quantile([.1, .25, .5, .75, .9]).round(1).tolist()
    print(f"Surface simulée / observée : médiane {q[2]} ; quartiles {q[1]} à {q[3]} ; déciles {q[0]} à {q[4]}")
    print(f"  surestimée : {(v.rapport_surface > 1).mean():.0%} ; entre la moitié et le double : {v.rapport_surface.between(.5, 2).mean():.0%} ; plus de 10 fois : {(v.rapport_surface > 10).mean():.0%}")
    c = np.corrcoef(v.surface_simulee_ha.rank(), v.surface_observee_ha.rank())[0, 1]
    print(f"  corrélation de rang entre surfaces : {c:.2f}")
    e = v.ecart_direction_deg.dropna()
    rng = np.random.default_rng(42)
    b = [rng.choice(e, len(e)).mean() for _ in range(5000)]
    print(f"Direction mesurable : {len(e)} feux ; écart moyen {e.mean():.0f}° (95 % : {np.percentile(b, 2.5):.0f} à {np.percentile(b, 97.5):.0f}°), médian {e.median():.0f}° ;"
          f" à moins de 45° : {(e <= 45).mean():.0%} (hasard : 90° et 25 %)")
    print(f"Durée médiane {v.duree_h.median():.1f} h ; surface observée médiane {v.surface_observee_ha.median():.0f} ha ; simulée {v.surface_simulee_ha.median():.0f} ha")
    for nom, m in (("vent < 20 km/h", v.vent < 20), ("20 à 30 km/h", v.vent.between(20, 30, inclusive="left")), ("30 km/h et plus", v.vent >= 30)):
        k = v[m]
        if len(k):
            print(f"  {nom} : {len(k)} feux, rapport médian {k.rapport_surface.median():.1f}, écart de direction moyen {k.ecart_direction_deg.mean():.0f}°")


if __name__ == "__main__":
    main()
