"""FireWatch BI : rattrapage historique des détections VIIRS (S-NPP, NOAA-20, NOAA-21) sur le nord de la Tunisie.

À lancer une seule fois (ou pour reconstruire l'historique). La collecte récurrente est faite par le job Talend
J0_nasa_nrt ; ce script ne sert qu'à initialiser les fichiers que J1 charge en zone de transit.

Produit dans data/nord :
  nasa_nord_2024.csv, nasa_nord_2025.csv        archive consolidée (traitement standard, SP), trois satellites
  nasa_comblement_archive_2026.csv              archive consolidée 2026 (jusqu'à la dernière date publiée par la NASA)
  nasa_comblement_temps_reel.csv                flux temps quasi réel (NRT) après la fin de l'archive

Usage : python etl/rattrapage_historique.py [--debut 2024-01-01]
La clé FIRMS est lue dans NASA_FIRMS_KEY ou dans secrets/cle_nasa.txt (jamais écrite dans le dépôt).
"""
import argparse
import csv
import datetime as dt
import io
import os
import pathlib
import sys
import time
import urllib.request

RACINE = pathlib.Path(__file__).resolve().parents[1]
NORD = RACINE / "data" / "nord"
EMPRISE = "8.0,36.0,11.0,37.5"
SATELLITES = ["SNPP", "NOAA20", "NOAA21"]
COLONNES = ["latitude", "longitude", "bright_ti4", "scan", "track", "acq_date", "acq_time", "satellite", "instrument",
            "confidence", "version", "bright_ti5", "frp", "daynight", "type", "flux_nasa"]
API = "https://firms.modaps.eosdis.nasa.gov/api"


def cle_api():
    cle = os.environ.get("NASA_FIRMS_KEY", "").strip()
    if not cle:
        cle = (RACINE / "secrets" / "cle_nasa.txt").read_text(encoding="utf-8").strip()
    return cle


def appel(url, essais=4):
    for n in range(1, essais + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "FireWatchBI-projet-etudiant/3.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read().decode("utf-8")
        except Exception as e:  # réseau, quota : on attend et on réessaie
            if n == essais:
                raise
            time.sleep(3 * n)


def disponibilite(cle):
    """Dates minimale et maximale publiées par la NASA pour chaque produit."""
    dispo = {}
    for ligne in csv.DictReader(io.StringIO(appel(f"{API}/data_availability/csv/{cle}/ALL"))):
        dispo[ligne["data_id"]] = (dt.date.fromisoformat(ligne["min_date"]), dt.date.fromisoformat(ligne["max_date"]))
    return dispo


def collecter(cle, produit, debut, fin, flux):
    """Appelle l'API Area par blocs de 5 jours ; renvoie les lignes normalisées (clé naturelle -> ligne)."""
    lignes, d, appels = {}, debut, 0
    while d <= fin:
        jours = min(5, (fin - d).days + 1)
        texte = appel(f"{API}/area/csv/{cle}/{produit}/{EMPRISE}/{jours}/{d.isoformat()}")
        appels += 1
        if not texte.startswith("latitude"):
            raise RuntimeError(f"Réponse NASA non conforme pour {produit} au {d} : {texte[:80]!r}")
        for l in csv.DictReader(io.StringIO(texte)):
            l["flux_nasa"] = flux
            l.setdefault("type", "")
            if flux == "NRT":
                l["type"] = ""
            lignes[(l["satellite"], l["acq_date"], l["acq_time"], l["latitude"], l["longitude"])] = [l.get(c, "") for c in COLONNES]
        d += dt.timedelta(days=jours)
        time.sleep(0.25)
    print(f"  {produit:18s} {debut} -> {fin} : {appels:4d} appels, {len(lignes):6d} détections", flush=True)
    return lignes


def ecrire(nom, lignes):
    tri = sorted(lignes.values(), key=lambda v: (v[5], v[6].zfill(4), v[7], v[0], v[1]))
    tmp = NORD / ("_tmp_" + nom)
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLONNES)
        w.writerows(tri)
    os.replace(tmp, NORD / nom)
    print(f"{nom} : {len(tri)} lignes", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--debut", default="2024-01-01")
    a = p.parse_args()
    debut = dt.date.fromisoformat(a.debut)
    cle = cle_api()
    dispo = disponibilite(cle)
    aujourdhui = dt.datetime.now(dt.timezone.utc).date()
    # Fin de l'archive commune aux trois satellites : au-delà, on passe au flux temps quasi réel
    fin_sp = min(dispo[f"VIIRS_{s}_SP"][1] for s in SATELLITES)
    print(f"Archive consolidée jusqu'au {fin_sp} ; temps quasi réel ensuite, jusqu'au {aujourdhui}", flush=True)

    sp = {}
    for s in SATELLITES:
        d0 = max(debut, dispo[f"VIIRS_{s}_SP"][0])
        sp.update(collecter(cle, f"VIIRS_{s}_SP", d0, fin_sp, "SP"))
    for annee in sorted({int(k[1][:4]) for k in sp}):
        nom = f"nasa_nord_{annee}.csv" if annee <= 2025 else f"nasa_comblement_archive_{annee}.csv"
        ecrire(nom, {k: v for k, v in sp.items() if k[1].startswith(str(annee))})

    nrt = {}
    for s in SATELLITES:
        d0, d1 = dispo[f"VIIRS_{s}_NRT"]
        d0 = max(d0, fin_sp + dt.timedelta(days=1))
        if d0 <= min(d1, aujourdhui):
            nrt.update(collecter(cle, f"VIIRS_{s}_NRT", d0, min(d1, aujourdhui), "NRT"))
        else:
            print(f"  VIIRS_{s}_NRT : aucun jour publié après le {fin_sp}", flush=True)
    ecrire("nasa_comblement_temps_reel.csv", nrt)


if __name__ == "__main__":
    sys.exit(main())
