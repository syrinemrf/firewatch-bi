import datetime as dt

import pandas as pd
import plotly.graph_objects as go
import pydeck as pdk
import streamlit as st

from lib.db import requete
from lib.etat import bandeau, duree, etat_donnees, libelle_etat
from lib.idf import carte_zones
from lib.geo import contour_tunisie, hex_rgb, nom_zone, zones_voronoi
from lib.ui import ACCENT, COULEUR_CLASSE, date_longue, decision, entete, kpi, nombre, palette, pastille, source, style_carte

p = entete("Surveillance temps réel",
           "La chaîne Talend J_TEMPS_REEL interroge NASA FIRMS (feux quasi temps réel, latence de 3 h environ) et Open-Meteo toutes les "
           "3 heures, recalcule les mesures et l'indice de danger. Cette page se met à jour seule chaque minute.")

c1, c2 = st.columns([1, 3])
demo = c1.toggle("Rejouer un épisode passé", value=False, help="Affiche la situation telle qu'elle était à une date passée, avec les données réelles de l'entrepôt.")
if demo:
    jour = c2.date_input("Situation du", value=dt.date(2026, 7, 20), min_value=dt.date(2024, 1, 8), max_value=dt.date(2026, 11, 1), format="DD/MM/YYYY")
    st.info(f"Rejeu : situation du {jour:%d/%m/%Y} à 14 h UTC.")


@st.fragment(run_every="60s")
def suivi():
    maintenant = pd.Timestamp(jour, tz="UTC") + pd.Timedelta(hours=14) if demo else pd.Timestamp.now(tz="UTC")
    e = etat_donnees()
    if not demo:
        bandeau(e, "surveiller")
    f = requete("SELECT * FROM dwh.v_fraicheur").iloc[0]
    det = requete("""SELECT observation_utc, latitude::float8 AS lat, longitude::float8 AS lon, zone_code, frp_mw::float8 AS frp,
                            confiance_niveau, jour_nuit, flux_origine
                     FROM dwh.v_detection_retenue
                     WHERE observation_utc > CAST(:t AS timestamptz) - interval '7 days' AND observation_utc <= CAST(:t AS timestamptz)
                     ORDER BY observation_utc DESC""", t=maintenant.isoformat())
    det["age_h"] = (maintenant - pd.to_datetime(det.observation_utc, utc=True)).dt.total_seconds() / 3600
    prev = requete("""SELECT date_jour, zone_code, statut_meteo, probabilite_feu::float8 AS p, classe_danger, facteur_principal
                      FROM dwh.v_jour_zone WHERE date_jour BETWEEN CAST(:d AS date) AND CAST(:d AS date) + 3 ORDER BY date_jour, zone_code""",
                   d=maintenant.tz_convert("Africa/Tunis").date())
    lots = requete("""SELECT job, flux, debut, statut, duree_s, lignes_lues, lignes_chargees, lignes_rejetees FROM dwh.v_kpi_technique
                      ORDER BY debut DESC LIMIT 12""")

    d24 = det[det.age_h <= 24]
    fort = prev[prev.classe_danger.isin(["élevé", "très élevé"])]
    # contexte : dernier feu connu, activité sur 30 jours comparée à la même période de l'année précédente, zone la plus exposée
    ctx = requete("""SELECT max(observation_utc) FILTER (WHERE observation_utc <= CAST(:t AS timestamptz)) AS dernier,
                            count(*) FILTER (WHERE observation_utc >  CAST(:t AS timestamptz) - interval '30 days'
                                               AND observation_utc <= CAST(:t AS timestamptz)) AS n30,
                            count(*) FILTER (WHERE observation_utc >  CAST(:t AS timestamptz) - interval '1 year 30 days'
                                               AND observation_utc <= CAST(:t AS timestamptz) - interval '1 year') AS n30_an_passe
                     FROM dwh.v_detection_retenue""", t=maintenant.isoformat()).iloc[0]
    dernier = pd.Timestamp(ctx.dernier) if ctx.dernier is not None else None
    jours_sans = (maintenant - dernier.tz_convert("UTC")).days if dernier is not None else None
    auj = prev[prev.date_jour == prev.date_jour.min()].sort_values("p", ascending=False) if len(prev) else prev
    c = st.columns(4)
    kpi(c[0], "Feux sur 24 heures", nombre(len(d24)),
        f"dernier feu : {dernier:%d/%m/%Y}, il y a {jours_sans} j" if (len(d24) == 0 and dernier is not None) else f"{nombre(d24.frp.sum(), 0)} MW cumulés",
        accent=len(d24) > 0)
    kpi(c[1], "Feux sur 30 jours", nombre(int(ctx.n30)), f"même période l'an dernier : {int(ctx.n30_an_passe)}",
        variation=(100 * (ctx.n30 / ctx.n30_an_passe - 1)) if ctx.n30_an_passe else None, bon_si_baisse=True)
    if len(auj):
        z0 = auj.iloc[0]
        kpi(c[2], "Zone la plus exposée aujourd'hui", nom_zone(z0.zone_code), f"{z0.p * 100:.0f} % · {z0.classe_danger} · {z0.facteur_principal}",
            accent=z0.classe_danger in ("élevé", "très élevé"))
    else:
        kpi(c[2], "Zone la plus exposée aujourd'hui", "–", "pas de prévision disponible")
    etat_txt, etat_coul = libelle_etat(e)
    kpi(c[3], "Dernière collecte", duree(e["age_h"]) if not demo else "rejeu",
        (f"<b style='color:{etat_coul}'>données {etat_txt.split(' (')[0]}</b> · " if not demo else "")
        + f"{int(f.nb_lots_en_echec)} lot(s) en échec · vérifié à {pd.Timestamp.now(tz='UTC'):%H:%M} UTC",
        accent=(not demo and e["niveau"] != "ok"))

    if not demo and e["niveau"] == "perime":
        decision("Situation", "<b>Surveillance impossible depuis ce tableau : la chaîne de collecte ne tourne plus</b> "
                 f"(dernière exécution réussie il y a {duree(e['age_h'])}). L'absence de feu affichée ne prouve rien : "
                 "relancer la chaîne avant toute conclusion.")
    elif len(d24):
        z = d24.groupby("zone_code").size().sort_values(ascending=False)
        decision("Action immédiate", f"{len(d24)} feu(x) actif(s) détecté(s) en 24 h, principalement en <b>{nom_zone(z.index[0])}</b>. "
                 "Vérifier sur place les détections de confiance élevée et informer la protection civile du secteur.")
    elif len(fort):
        decision("Action préventive", "Aucun feu actif en 24 h, mais danger élevé prévu en "
                 + ", ".join(f"<b>{nom_zone(z)}</b>" for z in fort.zone_code.unique()) + " : maintenir les patrouilles.")
    else:
        depuis = f" Dernier feu détecté le {dernier:%d/%m/%Y} ({jours_sans} jours)." if (dernier is not None and jours_sans) else ""
        decision("Situation", "Aucun feu actif détecté en 24 h et aucun danger élevé prévu : surveillance normale." + depuis)

    g1, g2 = st.columns([3, 2])
    with g1:
        auj = prev[prev.date_jour == prev.date_jour.min()] if len(prev) else prev
        if len(det):
            pts, titre = det[["lat", "lon"]], "feux des 7 derniers jours"
        else:
            dern = requete("SELECT max(date_jour) AS d FROM dwh.v_detection_retenue WHERE observation_utc <= CAST(:t AS timestamptz)",
                           t=maintenant.isoformat()).iloc[0].d
            pts = requete("SELECT latitude::float8 AS lat, longitude::float8 AS lon FROM dwh.v_detection_retenue WHERE date_jour = :d", d=dern) \
                if dern is not None else det[["lat", "lon"]]
            titre = f"derniers feux détectés ({pd.Timestamp(dern):%d/%m/%Y})" if dern is not None else "aucun feu"
        st.markdown(f"**Danger du jour et {titre}**")
        carte_zones(auj, pts, hauteur=420, zoom=7.0)
        source("Zones colorées par classe de danger du jour (Indice de Danger FireWatch). Points noirs : détections retenues.")
    with g2:
        st.markdown("**Danger prévu**")
        if len(prev):
            tab = prev.pivot(index="zone_code", columns="date_jour", values="classe_danger")
            pp = prev.pivot(index="zone_code", columns="date_jour", values="p")
            lignes = "".join(
                f"<tr><td style='padding:4px 8px 4px 0;white-space:nowrap'>{nom_zone(z)}</td>" +
                "".join(f"<td style='padding:4px'>{pastille(tab.loc[z, d])}<div style='font-size:.72rem;color:{p['doux']}'>{pp.loc[z, d] * 100:.0f} %</div></td>"
                        for d in tab.columns) + "</tr>" for z in tab.index)
            entete_t = "".join(f"<th style='text-align:left;font-weight:600;font-size:.78rem;color:{p['doux']};padding:4px'>{pd.Timestamp(d):%d/%m}</th>" for d in tab.columns)
            st.markdown(f"<table style='border-collapse:collapse;width:100%'><tr><th></th>{entete_t}</tr>{lignes}</table>", unsafe_allow_html=True)
        else:
            st.caption("Pas de prévision disponible pour cette date.")
        st.markdown("**Dernières exécutions de la chaîne**")
        st.dataframe(lots.assign(debut=pd.to_datetime(lots.debut).dt.strftime("%d/%m %H:%M")), hide_index=True, width="stretch", height=240,
                     column_config={"job": "Job", "flux": "Flux", "debut": "Début (UTC)", "statut": "Statut", "duree_s": "Durée (s)",
                                    "lignes_lues": "Lues", "lignes_chargees": "Chargées", "lignes_rejetees": "Rejetées"})


suivi()
