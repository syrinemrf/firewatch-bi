"""Rattrapage ponctuel des détections NASA FIRMS NRT quand la chaîne temps réel n'a pas tourné pendant plus de 14 jours.

J0_nasa_nrt ne remonte que 14 jours en arrière. Si la tâche planifiée s'est arrêtée plus longtemps, ce script comble la
période manquante dans data/nord/nasa_comblement_temps_reel.csv, avec le même format et la même clé de dédoublonnage que J0
(latitude|longitude|date|heure). Relancer ensuite deploy/lancer_temps_reel.bat pour charger le fichier.

Usage :  python rattrapage_nasa_nrt.py 2026-11-03 2026-11-30
Clé : variable NASA_FIRMS_KEY, sinon D:/FireWatchBI/secrets/cle_nasa.txt (jamais affichée).
Fichier : variable FIREWATCH_NRT_CSV, sinon D:/FireWatchBI/data/nord/nasa_comblement_temps_reel.csv.
"""
import datetime as dt
import os
import sys
import time
import urllib.request
from pathlib import Path

# fichier d'état lu par J1 ; variable FIREWATCH_NRT_CSV pour un autre emplacement (dépôt GitHub : data/nord/...)
CIBLE = Path(os.environ.get("FIREWATCH_NRT_CSV", "D:/FireWatchBI/data/nord/nasa_comblement_temps_reel.csv"))
BBOX = "8.0,36.0,11.0,37.5"


def cle() -> str:
    k = os.environ.get("NASA_FIRMS_KEY", "").strip()
    return k or Path("D:/FireWatchBI/secrets/cle_nasa.txt").read_text(encoding="utf-8").strip()


def main(debut: dt.date, fin: dt.date):
    lignes, entete, migrer = {}, None, False
    if CIBLE.exists():
        for i, l in enumerate(CIBLE.read_text(encoding="utf-8").splitlines()):
            l = l.strip()
            if not l:
                continue
            if i == 0:
                entete = l
                migrer = ",type," not in l  # ancien format de J0 (sans colonne type) : on l'insère
                if migrer:
                    entete = l.replace(",flux_nasa", ",type,flux_nasa")
                continue
            if migrer and l.endswith(",NRT") and not l.endswith(",,NRT"):
                l = l[:-4] + ",,NRT"
            v = l.split(",")
            if len(v) >= 7:
                lignes[f"{v[0]}|{v[1]}|{v[5]}|{v[6]}"] = l
    avant, ok, recues, k = len(lignes), 0, 0, cle()
    d = debut
    while d <= fin:
        n = min(5, (fin - d).days + 1)
        url = f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/{k}/VIIRS_SNPP_NRT/{BBOX}/{n}/{d}"
        req = urllib.request.Request(url, headers={"User-Agent": "FireWatchBI-projet-etudiant/2.1"})
        try:
            texte = urllib.request.urlopen(req, timeout=120).read().decode("utf-8")
        except Exception as e:  # noqa: BLE001
            print(f"Échec appel NASA ({e.__class__.__name__}, début {d})")
            texte = ""
        if texte.startswith("latitude"):
            ok += 1
            for i, l in enumerate(texte.splitlines()):
                l = l.strip()
                if not l:
                    continue
                if i == 0:
                    entete = entete or l + ",type,flux_nasa"
                    continue
                v = l.split(",")
                if len(v) >= 7:
                    # colonne type vide : J1 lit par position, comme pour les fichiers d'archive (type = 9 dans J2)
                    lignes[f"{v[0]}|{v[1]}|{v[5]}|{v[6]}"] = l + ",,NRT"
                    recues += 1
        elif texte:
            print(f"Réponse NASA non conforme (début {d}) : {texte[:80]!r}")
        d += dt.timedelta(days=n)
        time.sleep(1)
    if ok == 0:
        sys.exit("Aucune réponse valable de l'API NASA : fichier inchangé")
    tmp = CIBLE.with_suffix(".tmp")
    tmp.write_text(entete + "\n" + "".join(l + "\n" for l in lignes.values()), encoding="utf-8")
    tmp.replace(CIBLE)
    print(f"{ok} appel(s) valable(s), {recues} détections reçues du {debut} au {fin}, {len(lignes) - avant} nouvelles, {len(lignes)} dans le fichier")


if __name__ == "__main__":
    main(dt.date.fromisoformat(sys.argv[1]), dt.date.fromisoformat(sys.argv[2]))
