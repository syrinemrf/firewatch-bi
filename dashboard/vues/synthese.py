import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib.db import requete
from lib.geo import NOMS_ZONES, nom_zone
from lib.idf import carte_zones, previsions
from lib.ui import ACCENT, CLASSES, date_longue, COULEUR_CLASSE, decision, entete, figure, kpi, nombre, palette, pastille, source

df, ref = previsions()
jours = sorted(d for d in df.date_jour.unique() if d >= ref)[:4]
p = entete(f"Synthèse du {pd.Timestamp(ref):%d/%m/%Y}",
           "Danger de feu attendu par zone dans les prochains jours, activité observée et état des données. "
           "Une page pour décider où porter la surveillance.")

# ------------------------------------------------------------------ décision du jour
demain = jours[1] if len(jours) > 1 else jours[0]
horizon = df[df.date_jour.isin(jours)]
alerte = horizon[horizon.classe_danger.isin(["élevé", "très élevé"])]
dj = df[df.date_jour == demain].sort_values("p", ascending=False)
tete = dj.iloc[0]
if len(alerte):
    zs = alerte.sort_values("p", ascending=False).drop_duplicates("zone_code")
    liste = ", ".join(f"<b>{nom_zone(r.zone_code)}</b> ({r.classe_danger} le {pd.Timestamp(r.date_jour):%d/%m}, {r.facteur_principal})"
                      for r in zs.itertuples())
    decision("Décision recommandée", f"Renforcer la surveillance et pré-positionner les moyens de première intervention dans : {liste}.")
else:
    decision("Décision recommandée",
             f"Aucun niveau élevé prévu d'ici le {pd.Timestamp(jours[-1]):%d/%m}. Surveillance normale ; zone à suivre en priorité "
             f"{'demain' if demain != ref else 'aujourd’hui'} : "
             f"<b>{nom_zone(tete.zone_code)}</b>, probabilité {tete.p * 100:.0f} % ({tete.classe_danger}, facteur principal : {tete.facteur_principal}).")

# ------------------------------------------------------------------ tuiles par zone
st.markdown(f"##### Danger prévu {date_longue(demain)}")
cols = st.columns(6)
for c, r in zip(cols, dj.sort_values("zone_code").itertuples()):
    suite = df[(df.zone_code == r.zone_code) & df.date_jour.isin(jours)].sort_values("date_jour")
    bande = "".join(f'<span title="{pd.Timestamp(s.date_jour):%d/%m} : {s.classe_danger}" style="display:inline-block;width:22%;height:6px;'
                    f'margin-right:3%;border-radius:2px;background:{COULEUR_CLASSE.get(s.classe_danger)}"></span>' for s in suite.itertuples())
    c.markdown(f'<div class="fw-zone"><div class="z">{r.zone_code}</div><div class="n">{NOMS_ZONES[r.zone_code]}</div><div class="p">{r.p * 100:.0f} %</div>'
               f'{pastille(r.classe_danger)}<div class="c" style="margin-top:6px">facteur : {r.facteur_principal}</div>'
               f'<div style="margin-top:8px">{bande}</div><div class="c">{" · ".join(f"{pd.Timestamp(d):%d/%m}" for d in jours)}</div></div>',
               unsafe_allow_html=True)
source("Probabilité qu'au moins un feu soit détecté dans la zone ce jour-là (Indice de Danger FireWatch, calculé dans Talend). "
       "La barre montre la classe pour les jours suivants.")

# ------------------------------------------------------------------ indicateurs de l'année
annee = pd.Timestamp(ref).year
cumul = requete("""SELECT annee, count(*) FILTER (WHERE date_jour <= make_date(annee, :m, :j)) AS n_periode,
                          sum(frp_mw) FILTER (WHERE date_jour <= make_date(annee, :m, :j))::float8 AS frp_periode, count(*) AS n
                   FROM dwh.v_detection_retenue GROUP BY annee ORDER BY annee""", m=pd.Timestamp(ref).month, j=min(pd.Timestamp(ref).day, 28))
jz = requete("""SELECT annee, count(*) FILTER (WHERE jour_avec_feu AND date_jour <= make_date(annee, :m, :j)) AS jours_feu,
                       count(*) FILTER (WHERE classe_danger IN ('élevé', 'très élevé') AND date_jour <= make_date(annee, :m, :j)) AS jours_danger
                FROM dwh.v_jour_zone GROUP BY annee ORDER BY annee""", m=pd.Timestamp(ref).month, j=min(pd.Timestamp(ref).day, 28))
cu, ja = cumul.set_index("annee"), jz.set_index("annee")


def var(t, col, a):
    return None if (a - 1) not in t.index or not t.loc[a - 1, col] else 100 * (t.loc[a, col] / t.loc[a - 1, col] - 1)


st.markdown(f"##### Bilan {annee} au {pd.Timestamp(ref):%d/%m}, comparé à la même période de {annee - 1}")
c = st.columns(4)
kpi(c[0], "Feux détectés", nombre(cu.loc[annee, "n_periode"]), "détections VIIRS retenues", accent=True,
    variation=var(cu, "n_periode", annee), bon_si_baisse=True)
kpi(c[1], "Puissance radiative cumulée", f"{nombre(cu.loc[annee, 'frp_periode'] / 1000, 1)} GW", "somme des FRP, proxy de l'intensité",
    variation=var(cu, "frp_periode", annee), bon_si_baisse=True)
kpi(c[2], "Jours-zone avec feu", nombre(ja.loc[annee, "jours_feu"]), "sur 6 zones",
    variation=var(ja, "jours_feu", annee), bon_si_baisse=True)
kpi(c[3], "Jours-zone en danger élevé", nombre(ja.loc[annee, "jours_danger"]), "classes élevé et très élevé",
    variation=var(ja, "jours_danger", annee), bon_si_baisse=True)

# ------------------------------------------------------------------ carte + saisonnalité
g1, g2 = st.columns([5, 6])
with g1:
    st.markdown(f"##### Carte du danger le {pd.Timestamp(demain):%d/%m} et feux des 7 derniers jours")
    pts = requete("""SELECT latitude::float8 AS lat, longitude::float8 AS lon FROM dwh.v_detection_retenue
                     WHERE date_jour > CAST(:d AS date) - 7 AND date_jour <= CAST(:d AS date)""", d=ref)
    carte_zones(dj, pts, hauteur=400)
    source(f"Points : {len(pts)} détection(s) retenue(s) sur 7 jours. Zones : cellules de rattachement des détections aux 6 points d'analyse météo.")
with g2:
    m = requete("SELECT annee, mois, count(*) AS n FROM dwh.v_detection_retenue GROUP BY 1, 2 ORDER BY 1, 2")
    piv = m.pivot(index="mois", columns="annee", values="n").reindex(range(1, 13)).fillna(0)
    mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
    fig = go.Figure()
    annees = sorted(piv.columns)
    gris = [p["grille"], "#B9BEC4", "#8A9199"]
    for i, a in enumerate(annees):
        actuelle = a == annee
        y = piv[a].where(~((piv.index > pd.Timestamp(ref).month) & actuelle))
        fig.add_trace(go.Scatter(x=mois, y=y, name=str(a), mode="lines+markers" if actuelle else "lines",
                                 line=dict(color=ACCENT if actuelle else gris[min(i + 1, 2)], width=2.5 if actuelle else 2),
                                 marker=dict(size=8), hovertemplate=f"{a} · %{{x}} : %{{y:.0f}} détections<extra></extra>"))
    pic = piv[annee].idxmax() if annee in piv else 8
    fig.update_layout(title=f"Les feux se concentrent de juin à septembre ; {annee} culmine en {mois[pic - 1]}",
                      yaxis_title="détections retenues par mois", legend=dict(orientation="h", y=1.08, x=0))
    figure(fig, 400)
