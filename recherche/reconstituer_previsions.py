"""Reconstitue les prévisions météo passées par échéance (J+0 à J+7) pour les six zones du nord.

Source : API « Previous Runs » d'Open-Meteo, modèle ECMWF IFS 0,25°. Pour chaque heure, l'API rend la valeur
prévue par le modèle lancé 1, 2, ... 7 jours plus tôt. On agrège par jour UTC exactement comme le job J0_meteo
(Tmax, Tmin, humidité moyenne et minimale, pluie cumulée, vent maximal).

Sortie : data/verification/previsions_par_echeance.csv
         (zone_code, date_cible, echeance_j, tmax_c, tmin_c, humidite_moy_pct, humidite_min_pct, pluie_mm, vent_max_kmh, nb_heures)

Usage : python recherche/reconstituer_previsions.py [date_debut] [date_fin]
"""
import csv
import datetime as dt
import json
import sys
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "data" / "verification" / "previsions_par_echeance.csv"
ECHEANCES = range(0, 8)
VARS = ["temperature_2m", "relative_humidity_2m", "precipitation", "wind_speed_10m"]


def zones():
    """Coordonnées des points météo : dernière ligne de chaque zone dans le fichier d'atterrissage."""
    z = {}
    with open(RACINE / "data" / "nord" / "meteo_quotidienne_nord.csv", encoding="utf-8") as f:
        for l in csv.reader(f):
            if len(l) >= 12 and l[0].startswith("N"):
                z[l[0]] = (l[10], l[11])
    return dict(sorted(z.items()))


def appel(url):
    for essai in range(1, 6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "FireWatchBI-projet-etudiant/3.0"})
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"    essai {essai} : {e}", flush=True)
            time.sleep(5 * essai)
    raise SystemExit("Open-Meteo ne répond pas")


def main():
    debut = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date(2024, 1, 1)
    fin = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else dt.date.today()
    champs = []
    for v in VARS:
        for e in ECHEANCES:
            champs.append(v if e == 0 else f"{v}_previous_day{e}")
    lignes = []
    for zone, (lat, lon) in zones().items():
        d0 = debut
        while d0 <= fin:
            d1 = min(dt.date(d0.year, 12, 31), fin)
            url = ("https://previous-runs-api.open-meteo.com/v1/forecast?"
                   f"latitude={lat}&longitude={lon}&hourly={','.join(champs)}&start_date={d0}&end_date={d1}"
                   "&models=ecmwf_ifs025&timezone=GMT&wind_speed_unit=kmh")
            h = appel(url)["hourly"]
            jours = {}
            for i, t in enumerate(h["time"]):
                jours.setdefault(t[:10], []).append(i)
            for jour, idx in jours.items():
                for e in ECHEANCES:
                    suf = "" if e == 0 else f"_previous_day{e}"
                    T = [h["temperature_2m" + suf][i] for i in idx]
                    H = [h["relative_humidity_2m" + suf][i] for i in idx]
                    P = [h["precipitation" + suf][i] for i in idx]
                    W = [h["wind_speed_10m" + suf][i] for i in idx]
                    n = min(sum(x is not None for x in s) for s in (T, H, P, W))
                    if n < 20:      # journée incomplète : écartée, comme dans J0_meteo
                        continue
                    T, H, P, W = ([x for x in s if x is not None] for s in (T, H, P, W))
                    lignes.append([zone, jour, e, round(max(T), 1), round(min(T), 1), round(sum(H) / len(H), 1),
                                   round(min(H), 1), round(sum(P), 1), round(max(W), 1), n])
            print(f"  {zone} {d0} -> {d1} : {len(jours)} jours", flush=True)
            d0 = d1 + dt.timedelta(days=1)
            time.sleep(1)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["zone_code", "date_cible", "echeance_j", "tmax_c", "tmin_c", "humidite_moy_pct",
                    "humidite_min_pct", "pluie_mm", "vent_max_kmh", "nb_heures"])
        w.writerows(lignes)
    print(f"{SORTIE} : {len(lignes)} lignes", flush=True)


if __name__ == "__main__":
    main()
