"""Charge dans l'entrepôt l'historique reconstitué des prévisions de danger (une fois, puis après chaque nouvelle étude).

Entrée : data/verification/previsions_idf_reconstituees.csv, produit par recherche/etude_idf.py
Cible  : dwh.f_prevision_idf (origine = RECONSTITUEE), via la zone de transit stg.prevision_idf_brut.
Les prévisions opérationnelles déjà archivées par la chaîne ne sont jamais écrasées.

Usage : python etl/charger_previsions_reconstituees.py [url_postgresql]
        Sans argument, l'adresse est lue dans secrets/neon_url.txt (fichier hors dépôt).
"""
import io
import pathlib
import sys

import psycopg2

RACINE = pathlib.Path(__file__).resolve().parents[1]
CSV = RACINE / "data" / "verification" / "previsions_idf_reconstituees.csv"
COLONNES = ["zone_code", "date_cible", "echeance_j", "tmax_c", "humidite_min_pct", "vent_max_kmh",
            "feu_veille", "jours_feu_7j", "date_emission", "probabilite_feu"]


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else (RACINE / "secrets" / "neon_url.txt").read_text(encoding="utf-8").strip()
    texte = CSV.read_text(encoding="utf-8")
    entete = texte.splitlines()[0].split(",")
    assert entete == COLONNES, f"colonnes inattendues : {entete}"
    with psycopg2.connect(url) as c, c.cursor() as cur:
        cur.execute("TRUNCATE stg.prevision_idf_brut")
        cur.copy_expert(f"COPY stg.prevision_idf_brut ({', '.join(COLONNES)}) FROM STDIN WITH (FORMAT csv, HEADER true)", io.StringIO(texte))
        cur.execute("SELECT dwh.fn_charger_previsions_reconstituees()")
        n = cur.fetchone()[0]
        cur.execute("SELECT origine, count(*), min(date_emission), max(date_emission) FROM dwh.f_prevision_idf GROUP BY 1 ORDER BY 1")
        print(f"{n} prévisions reconstituées chargées")
        for ligne in cur.fetchall():
            print("  ", *ligne)


if __name__ == "__main__":
    main()
