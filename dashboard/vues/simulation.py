import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import pydeck as pdk
import streamlit as st

from lib.db import requete
from lib.geo import contour_tunisie, hex_rgb, nom_zone
from lib.ui import ACCENT, EAU, ORDRE_SCENARIOS, SCENARIOS, decision, entete, figure, kpi, nombre, palette, source, style_carte

ASSETS = Path(__file__).resolve().parent.parent / "assets"
p = entete("Scénarios de propagation",
           "Le modèle d'apprentissage profond FireSpreadNet (U-Net + Attention) est relancé sur de vrais départs de feu du nord tunisien, avec la "
           "météo réelle de l'entrepôt puis sous quatre scénarios « et si ». Pour dimensionner les moyens si la météo se dégrade.")

res = requete("SELECT * FROM dwh.v_simulation_resume ORDER BY date_ref, zone_depart, scenario_code")
if res.empty:
    st.info("Aucune simulation chargée : exécuter le job Talend J5_simulation.")
    st.stop()
res["depart"] = pd.to_datetime(res.date_ref).dt.strftime("%d/%m/%Y") + " · " + res.zone_depart.map(nom_zone)
departs = res.drop_duplicates("depart")
c1, c2 = st.columns([2, 3])
ecart = res.groupby("depart").surface_finale_ha.agg(lambda x: float(x.max()) / max(float(x.min()), 1.0))
nb = res.groupby("depart").size()
defaut = (ecart[nb >= 4] if (nb >= 4).any() else ecart).idxmax()
liste = departs.depart.tolist()
dep = c1.selectbox("Départ de feu réel (détections VIIRS du jour 0)", liste, index=liste.index(defaut))
r_dep = res[res.depart == dep].assign(o=lambda x: x.scenario_code.map(ORDRE_SCENARIOS.index)).sort_values("o")
lib = dict(zip(r_dep.scenario_code, r_dep.scenario_libelle))
sc = c2.segmented_control("Scénario affiché sur la carte", r_dep.scenario_code.tolist(), default=r_dep.scenario_code.iloc[0], format_func=lambda x: lib[x])
sc = sc or r_dep.scenario_code.iloc[0]
ex = r_dep[r_dep.scenario_code == sc].iloc[0]
obs = r_dep[r_dep.scenario_code == "OBS"].iloc[0] if (r_dep.scenario_code == "OBS").any() else ex
pire = r_dep.sort_values("surface_finale_ha", ascending=False).iloc[0]

c = st.columns(4)
kpi(c[0], "Surface finale, météo observée", f"{nombre(obs.surface_finale_ha)} ha", f"extinction J+{int(obs.jour_extinction)}" if pd.notna(obs.jour_extinction) else "non éteint à l'horizon", accent=True)
kpi(c[1], "Pire scénario", f"{nombre(pire.surface_finale_ha)} ha", f"{pire.scenario_libelle}")
kpi(c[2], "Aggravation possible", f"× {nombre(pire.surface_finale_ha / max(float(obs.surface_finale_ha), 1), 1)}", "pire scénario / météo observée")
kpi(c[3], "Distance maximale atteinte", f"{nombre(pire.distance_max_km, 1)} km", "depuis le foyer initial, pire scénario")

decision("Dimensionnement", f"Avec la météo observée, le modèle prévoit <b>{nombre(obs.surface_finale_ha)} ha</b>. Dans le pire scénario "
         f"({pire.scenario_libelle.lower()}), la surface atteint <b>{nombre(pire.surface_finale_ha)} ha</b> et le front s'éloigne jusqu'à "
         f"<b>{nombre(pire.distance_max_km, 1)} km</b> : c'est l'enveloppe à couvrir si une alerte vent fort est émise sur la zone.")

pas = requete("SELECT execution_code, scenario_code, scenario_libelle, indice_pas, surface_depuis_depart_ha::float8 AS s, "
              "taux_croissance_pct::float8 AS t, vent_kmh::float8 AS vent FROM dwh.v_simulation_pas WHERE date_ref = :d AND zone_depart = :z "
              "ORDER BY indice_pas", d=ex.date_ref, z=ex.zone_depart)
g1, g2 = st.columns([5, 6])
with g2:
    fig = go.Figure()
    for s_code in [s for s in ORDRE_SCENARIOS if s in pas.scenario_code.unique()]:
        g = pas[pas.scenario_code == s_code]
        fig.add_trace(go.Scatter(x=g.indice_pas, y=g.s, name=g.scenario_libelle.iloc[0], mode="lines+markers",
                                 line=dict(color=SCENARIOS[s_code], width=3 if s_code == sc else 2, dash="solid" if s_code != "OBS" else "dash"),
                                 marker=dict(size=8), hovertemplate=f"{g.scenario_libelle.iloc[0]}<br>J+%{{x}} : %{{y:.0f}} ha<extra></extra>"))
    fig.update_layout(title="Surface brûlée cumulée selon la météo", xaxis=dict(title="jour simulé", dtick=1, range=[-0.2, pas.indice_pas.max() + 0.2]),
                      yaxis_title="hectares", legend=dict(orientation="h", y=-0.22, x=0))
    figure(fig, 430)
with g1:
    k = st.slider("Jour affiché", 0, int(pas.indice_pas.max()), int(pas.indice_pas.max()), format="J+%d")
    chemin = ASSETS / str(ex.geojson_uri)
    gj = json.loads(chemin.read_text()) if chemin.exists() else {"features": []}
    sel = lambda couche, j: {"type": "FeatureCollection", "features": [f for f in gj["features"] if f["properties"]["pas"] == j and f["properties"]["couche"] == couche]}
    couches = [pdk.Layer("GeoJsonLayer", sel("brule", k), filled=True, stroked=False, get_fill_color=hex_rgb("#99301F", 150)),
               pdk.Layer("GeoJsonLayer", sel("front", k), filled=True, stroked=True, get_fill_color=hex_rgb("#E28E45", 220),
                         get_line_color=hex_rgb(p["fond"], 255), line_width_min_pixels=1),
               pdk.Layer("GeoJsonLayer", sel("brule", 0), filled=False, stroked=True, get_line_color=hex_rgb(p["texte"], 255), line_width_min_pixels=2)]
    ct = contour_tunisie()
    if ct:
        couches.insert(0, pdk.Layer("GeoJsonLayer", ct, filled=False, stroked=True, get_line_color=hex_rgb(p["doux"], 140), line_width_min_pixels=1))
    st.pydeck_chart(pdk.Deck(layers=couches, map_style=style_carte(),
                             initial_view_state=pdk.ViewState(latitude=float(ex.latitude_depart), longitude=float(ex.longitude_depart), zoom=10)), height=360)
    source(f"{lib[sc]}, J+{k}. Contour foncé : foyer initial ; rouge brique : surface brûlée ; orange : front actif. Cellules de 1 km.")

st.markdown("##### Qu'est-ce qui pilote la propagation ? (valeurs SHAP)")
sh = requete("SELECT libelle, valeur_entree::float8 AS v, shap_ha::float8 AS s, valeur_base_ha::float8 AS b FROM dwh.v_simulation_shap "
             "WHERE execution_code = :e ORDER BY abs_shap_ha", e=obs.execution_code)
gl = requete("SELECT libelle, avg(abs_shap_ha)::float8 AS m FROM dwh.v_simulation_shap GROUP BY 1 ORDER BY 2")
s1, s2 = st.columns(2)
with s1:
    if len(sh) and sh.s.abs().max() < 1:
        st.markdown("**Ce départ, météo observée**")
        st.caption("Pour ce départ, la surface prévue au jour 1 ne dépend pas de la météo (le feu s'éteint quelle que soit la variable modifiée) : "
                   "toutes les contributions SHAP sont nulles. Choisir un autre départ pour voir l'effet des variables.")
    else:
        fig = go.Figure(go.Bar(x=sh.s, y=[f"{l} = {nombre(v, 1)}" for l, v in zip(sh.libelle, sh.v)], orientation="h",
                               marker=dict(color=[ACCENT if x > 0 else EAU for x in sh.s], cornerradius=4),
                               hovertemplate="%{y}<br>%{x:+.0f} ha<extra></extra>"))
        fig.add_vline(x=0, line_color=p["doux"])
        fig.update_layout(title="Ce départ : hectares ajoutés (rouge) ou retirés (bleu) au jour 1",
                          xaxis_title=f"hectares par rapport à la référence ({nombre(sh.b.iloc[0] if len(sh) else 0)} ha)", showlegend=False)
        figure(fig, 360)
with s2:
    tete = gl.iloc[-1]
    fig = go.Figure(go.Bar(x=gl.m, y=gl.libelle, orientation="h", marker=dict(color=[ACCENT if l == tete.libelle else "#B9BEC4" for l in gl.libelle], cornerradius=4),
                           hovertemplate="%{y} : %{x:.0f} ha en moyenne<extra></extra>"))
    fig.update_layout(title=f"Sur toutes les simulations, « {tete.libelle.lower()} » pèse le plus", xaxis_title="|SHAP| moyen (ha)", showlegend=False)
    figure(fig, 360)

with st.expander("Fiche du modèle et limites"):
    m = requete("SELECT * FROM dwh.d_modele").iloc[0]
    st.markdown(f"""
- **Modèle** : {m.nom} ; seuil de décision {m.seuil_surface} ; pas de temps : 1 {m.unite_pas} ; cellules de {m.taille_cellule_km} km.
- **Apprentissage** : jeu « Next Day Wildfire Spread » (Huot et al., IEEE TGRS 2022), feux des États-Unis 2012-2020.
- **Entrées tunisiennes** : météo réelle de l'entrepôt ; sécheresse approchée par l'anomalie de pluie sur 90 jours ; végétation (NDVI) et population
  fixées par zone ; masque terre/mer. Contrainte ajoutée : un feu ne naît qu'à moins de 3 km du front actif.
- **Traçabilité** : commit `{str(m.git_commit)[:10]}`, empreinte des poids `{str(m.poids_sha256)[:12]}…`, inférence hors ligne sur CPU, chargement par le job Talend J5.
- **Limite** : modèle appliqué hors de son domaine d'apprentissage ; les surfaces servent à **comparer des scénarios**, pas à prévoir une surface exacte.
""")
