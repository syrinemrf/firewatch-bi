import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib.db import requete
from lib.etat import bandeau
from lib.geo import nom_zone
from lib.idf import MODELE, carte_zones, decomposition, previsions
from lib.ui import (nombre, ACCENT, CLASSES, COULEUR_CLASSE, EAU, NEUTRE, date_longue, decision, entete, figure, note, palette, pastille,
                    source)

df, ref = previsions()
p = entete("Prévision du danger de feu",
           "Indice de Danger FireWatch (IDF) : probabilité qu'au moins un feu soit détecté dans une zone un jour donné, "
           "calculée chaque jour dans le job Talend J3 à partir de la météo prévue. Contribution originale du projet.")
bandeau(contexte="planifier")

jours =sorted(d for d in df.date_jour.unique() if d >= ref)[:4]
choix = st.segmented_control("Jour", jours, default=jours[min(1, len(jours) - 1)],
                             format_func=lambda d: ("aujourd'hui" if d == ref else date_longue(d)))
choix = choix or jours[0]
j = df[df.date_jour == choix].sort_values("p", ascending=False)

g1, g2 = st.columns([6, 5])
with g1:
    carte_zones(j, hauteur=420)
with g2:
    fig = go.Figure(go.Bar(x=j.p * 100, y=[nom_zone(z) for z in j.zone_code], orientation="h",
                           marker=dict(color=[COULEUR_CLASSE[c] for c in j.classe_danger], cornerradius=4),
                           text=[f"{v * 100:.0f} %  {c}" for v, c in zip(j.p, j.classe_danger)], textposition="outside",
                           customdata=np.c_[j.facteur_principal, j.tmax, j.hmin, j.vent],
                           hovertemplate="%{y}<br>probabilité %{x:.0f} %<br>facteur principal : %{customdata[0]}<br>"
                                         "Tmax %{customdata[1]:.1f} °C · Hmin %{customdata[2]:.0f} % · vent %{customdata[3]:.0f} km/h<extra></extra>"))
    for s, n in [(5, "faible"), (15, "modéré"), (30, "élevé"), (50, "très élevé")]:
        fig.add_vline(x=s, line_dash="dot", line_color=p["bord"])
    fig.update_layout(title=f"Classement des zones, {date_longue(choix)}", xaxis=dict(title="probabilité de feu (%)",
                      range=[0, max(60, j.p.max() * 130)]), yaxis=dict(autorange="reversed"), showlegend=False)
    figure(fig, 420)

# ------------------------------------------------------------------ explication d'une zone
st.markdown("##### Pourquoi ce niveau ?")
z = st.selectbox("Zone", j.zone_code.tolist(), format_func=nom_zone)
r = j[j.zone_code == z].iloc[0]
dec = decomposition(z, choix, r.tmax, r.hmin, r.vent)
base = MODELE["intercept"]
c1, c2 = st.columns([5, 6])
with c1:
    st.markdown(f"**{nom_zone(z)}**, {date_longue(choix)} : {pastille(r.classe_danger)} probabilité **{r.p * 100:.0f} %**",
                unsafe_allow_html=True)
    st.markdown(f"""
| Variable prévue | Valeur |
|---|---|
| Température maximale | {nombre(r.tmax, 1)} °C |
| Humidité minimale | {r.hmin:.0f} % |
| Vent maximal | {r.vent:.0f} km/h |
| Pluie | {nombre(r.pluie, 1)} mm |
| Jours consécutifs sans pluie | {int(r.secs) if pd.notna(r.secs) else '–'} |
""")
    note(f"Facteur principal retenu par Talend : <b>{r.facteur_principal}</b>. Un vent <i>faible</i> augmente le risque d'occurrence : "
         "les brûlages agricoles et les départs de feu se font surtout par temps calme, alors que le vent fort pilote ensuite la "
         "<i>propagation</i> (voir la page Scénarios).")
with c2:
    d = dec.sort_values("contribution")
    fig = go.Figure(go.Bar(x=d.contribution, y=d.variable, orientation="h",
                           marker=dict(color=[ACCENT if v > 0 else EAU for v in d.contribution], cornerradius=4),
                           hovertemplate="%{y} : %{x:+.2f}<extra></extra>"))
    fig.add_vline(x=0, line_color=p["doux"])
    fig.update_layout(title="Ce qui augmente (rouge) ou réduit (bleu) le risque",
                      xaxis_title="contribution à la log-cote (référence : journée moyenne, zone N1)", showlegend=False)
    figure(fig, 300)
    source("Décomposition exacte du modèle logistique : log-cote = constante + somme des contributions ; probabilité = 1 / (1 + e<sup>−log-cote</sup>).")

# ------------------------------------------------------------------ fiche du modèle
st.divider()
st.markdown("### L'indice est-il fiable ?")
st.markdown(f'<div class="fw-sous">Modèle entraîné sur 2024-2025 (4 386 jours-zone) et évalué sur 2026, une année qu\'il n\'a jamais vue '
            f'(1 920 jours-zone). Cible : au moins une détection VIIRS retenue dans la zone ce jour-là.</div>', unsafe_allow_html=True)
e1, e2, e3 = st.columns(3)
with e1:
    ev = pd.DataFrame(MODELE["evaluation_2026"])
    fig = go.Figure(go.Bar(x=ev.AUC, y=ev.indicateur, orientation="h",
                           marker=dict(color=[ACCENT if "IDF" in i else NEUTRE for i in ev.indicateur], cornerradius=4),
                           text=[f"{a:.2f}".replace(".", ",") for a in ev.AUC], textposition="outside",
                           hovertemplate="%{y} : AUC %{x:.3f}<extra></extra>"))
    fig.update_layout(title="IDF : meilleure discrimination", xaxis=dict(title="AUC 2026 (0,5 = hasard)",
                      range=[0.5, 0.9]), showlegend=False)
    figure(fig, 320)
with e2:
    fi = requete("SELECT classe_danger, zone_jours, probabilite_annoncee::float8 AS a, frequence_observee::float8 AS o "
                 "FROM dwh.v_idf_fiabilite WHERE annee = 2026")
    fi["ordre"] = fi.classe_danger.map(CLASSES.index)
    fi = fi.sort_values("ordre")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, 70], y=[0, 70], mode="lines", line=dict(color=p["bord"], dash="dot"), hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=fi.a * 100, y=fi.o * 100, mode="lines+markers+text", text=fi.classe_danger, textposition=["bottom right", "top left", "top left", "top left", "top left"][:len(fi)],
                             marker=dict(size=10, color=[COULEUR_CLASSE[c] for c in fi.classe_danger], line=dict(color=p["fond"], width=2)),
                             line=dict(color=p["doux"], width=2), customdata=fi.zone_jours, showlegend=False,
                             hovertemplate="annoncé %{x:.0f} %, observé %{y:.0f} %<br>%{customdata} jours-zone<extra></extra>"))
    fig.update_layout(title="Calibration sur 2026", xaxis=dict(title="probabilité annoncée (%)", range=[0, 65]),
                      yaxis=dict(title="fréquence observée (%)", range=[0, 65]))
    figure(fig, 320)
with e3:
    pf = requete("SELECT decile, jours_feu_idf, jours_feu_score, jours_feu_total FROM dwh.v_idf_performance WHERE annee = 2026 ORDER BY decile")
    tot = pf.jours_feu_total.iloc[0]
    fig = go.Figure()
    for col, nom, coul in [("jours_feu_idf", "IDF", ACCENT), ("jours_feu_score", "Score de vigilance", NEUTRE)]:
        y = [0] + list(100 * pf[col].cumsum() / tot)
        fig.add_trace(go.Scatter(x=[0] + list(pf.decile * 10), y=y, name=nom, mode="lines+markers", line=dict(color=coul, width=2), marker=dict(size=8),
                                 hovertemplate=f"{nom} : les %{{x}} % de jours les plus risqués contiennent %{{y:.0f}} % des jours à feu<extra></extra>"))
    fig.add_trace(go.Scatter(x=[0, 100], y=[0, 100], mode="lines", line=dict(color=p["bord"], dash="dot"), name="hasard", hoverinfo="skip"))
    top20 = 100 * pf.jours_feu_idf.iloc[:2].sum() / tot
    fig.update_layout(title=f"Top 20 % des jours = {top20:.0f} % des feux", xaxis_title="part des jours-zone surveillés (%)",
                      yaxis_title="part des jours à feu couverts (%)", legend=dict(orientation="h", y=1.1, x=0))
    figure(fig, 320)

tb = requete("""SELECT (annee >= 2026) AS test, avg(jour_avec_feu::int)::float8 AS taux, avg(probabilite_feu)::float8 AS annonce
                 FROM dwh.v_jour_zone WHERE statut_meteo <> 'PREVISION' AND probabilite_feu IS NOT NULL GROUP BY 1""").set_index("test")
t_app, t_test = (tb.loc[False, "taux"] if False in tb.index else None), (tb.loc[True, "taux"] if True in tb.index else None)
sens = ("sous-estimé" if (t_test or 0) > tb.loc[True, "annonce"] else "surestimé") if t_test is not None else "suivi"
decision("Comment l'utiliser", "Classe <b>élevé</b> ou <b>très élevé</b> (probabilité ≥ 30 %) : patrouilles et moyens pré-positionnés. "
         "Classe <b>modéré</b> : vigilance renforcée, interdiction des brûlages. "
         + (f"Depuis 2026, la probabilité annoncée a {sens} la fréquence réelle (jours-zone avec feu : {nombre(100 * t_test, 1)} % "
            f"contre {nombre(100 * t_app, 1)} % en 2024-2025) : l'indice classe bien les jours mais doit être recalibré chaque année. "
            if t_test is not None and t_app is not None else "")
         + f"Score de Brier {nombre(MODELE['brier'], 3)} contre {nombre(MODELE['brier_reference'], 3)} pour la climatologie "
         f"(gain de {100 * (1 - MODELE['brier'] / MODELE['brier_reference']):.0f} %).")
