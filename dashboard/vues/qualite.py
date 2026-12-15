import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib.db import requete
from lib.ui import ACCENT, EAU, NEUTRE, decision, entete, figure, kpi, nombre, palette, source

p = entete("Qualité des données",
           "Ce que la chaîne Talend a écarté, pourquoi, et la preuve que les mesures calculées dans les tMap sont justes. "
           "À consulter avant de s'appuyer sur un chiffre.")

ctl = requete("SELECT controle, execute_le, ecarts, total, statut FROM dwh.v_controle_qualite ORDER BY controle")
q = requete("SELECT * FROM dwh.v_qualite_detection")
lots = requete("SELECT * FROM dwh.v_kpi_technique ORDER BY debut DESC")
rej = requete("SELECT job, cible, cause, count(*) AS n FROM ops.rejet GROUP BY 1, 2, 3 ORDER BY n DESC")

tot, ret = int(q.nb_detections.sum()), int(q.nb_retenues.sum())
c = st.columns(4)
kpi(c[0], "Détections brutes chargées", nombre(tot), "archive + temps réel, sans doublon")
kpi(c[1], "Retenues comme feux de végétation", nombre(ret), f"{100 * ret / max(tot, 1):.0f} % du brut", accent=True)
kpi(c[2], "Contrôles croisés conformes", f"{int((ctl.statut == 'CONFORME').sum())} / {len(ctl)}", "Java (tMap) contre SQL")
kpi(c[3], "Lignes rejetées", nombre(int(rej.n.sum()) if len(rej) else 0), "format ou clé invalide, tracées dans ops.rejet")

if len(ctl) and (ctl.statut == "CONFORME").all():
    decision("Verdict", "Les règles métier exécutées en Java dans les tMap donnent exactement le même résultat que leur recalcul en SQL : "
             "les mesures des tables de faits peuvent être utilisées sans réserve.")
else:
    decision("Verdict", "Au moins un contrôle croisé est en écart : vérifier ops.controle_qualite avant d'utiliser les chiffres.")

g1, g2 = st.columns([6, 5])
with g1:
    motif = q.assign(motif=lambda d: d.apply(lambda r: "retenues (feux de végétation)" if r.nb_retenues > 0 else
                     ("hors du pays" if not r.est_dans_pays else
                      ("source fixe déduite (R9)" if r.type_infere else
                       ("source terrestre fixe" if "fixe" in r.type_libelle else
                        ("en mer" if "mer" in r.type_libelle else "autre exclusion")))), axis=1))
    m = motif.groupby("motif").nb_detections.sum().sort_values()
    coul = {"retenues (feux de végétation)": ACCENT}
    fig = go.Figure(go.Bar(x=m.values, y=m.index, orientation="h", marker=dict(color=[coul.get(i, NEUTRE) for i in m.index], cornerradius=4),
                           text=[f"{v:,}".replace(",", " ") for v in m.values], textposition="outside",
                           hovertemplate="%{y} : %{x} détections<extra></extra>"))
    fig.update_layout(title=f"{100 * (tot - ret) / max(tot, 1):.0f} % des détections brutes ne sont pas des feux de végétation",
                      xaxis_title="détections", showlegend=False, xaxis_range=[0, m.max() * 1.18])
    figure(fig, 330)
    source("R9 : un point de type « présumé végétation » observé au même endroit sur 10 jours ou plus est reclassé en source fixe "
           "(torchère, usine). R12 : point hors du contour officiel du pays (geoBoundaries).")
with g2:
    st.markdown("**Contrôles croisés (dernière exécution)**")
    st.dataframe(ctl[["controle", "statut", "ecarts", "total"]], hide_index=True, width="stretch",
                 column_config={"controle": "Contrôle", "ecarts": "Écarts", "total": "Lignes", "statut": "Statut"})
    if len(ctl):
        source(f"Exécutés par le job J4 le {pd.Timestamp(ctl.execute_le.max()):%d/%m/%Y à %H:%M} UTC. Tolérance : 0,1 % d'écart.")
    st.markdown("**Rejets par cause**")
    if len(rej):
        st.dataframe(rej, hide_index=True, width="stretch",
                     column_config={"job": "Job", "cible": "Table visée", "cause": "Cause du rejet", "n": "Lignes"})
        source("Un doublon est une détection déjà présente dans l'entrepôt (même satellite, instant et position) : "
               "elle est écartée à chaque passage, ce n'est pas une perte de données.")
    else:
        st.caption("Aucune ligne rejetée lors du dernier chargement.")

st.markdown("##### Historique des chargements")
lots["debut"] = pd.to_datetime(lots.debut)
fig = go.Figure()
for statut, coul in [("SUCCES", EAU), ("ECHEC", ACCENT), ("EN_COURS", NEUTRE)]:
    l = lots[lots.statut == statut]
    if len(l):
        fig.add_trace(go.Scatter(x=l.debut, y=l.lignes_chargees, mode="markers", name=statut.lower().replace("succes", "succès"),
                                 marker=dict(size=9, color=coul, line=dict(color=p["fond"], width=1.5)), customdata=l[["job", "flux", "duree_s"]],
                                 hovertemplate="%{customdata[0]} · %{customdata[1]}<br>%{x|%d/%m %H:%M} · %{y} lignes · %{customdata[2]:.1f} s<extra></extra>"))
fig.update_layout(title="Chaque point est un lot Talend ; un échec apparaîtrait en rouge", yaxis=dict(title="lignes chargées"), xaxis=dict(tickformat="%d/%m"),
                  legend=dict(orientation="h", y=1.1, x=0))
figure(fig, 280)
with st.expander("Détail des lots"):
    st.dataframe(lots.assign(debut=lots.debut.dt.strftime("%d/%m/%Y %H:%M")), hide_index=True, width="stretch")
