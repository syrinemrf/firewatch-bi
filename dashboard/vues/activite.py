import numpy as np
import pandas as pd
import plotly.graph_objects as go
import pydeck as pdk
import streamlit as st

from lib.db import requete
from lib.etat import etat_donnees
from lib.geo import NOMS_ZONES, contour_tunisie, hex_rgb, nom_zone, zones_voronoi
from lib.ui import MOIS, ACCENT, NEUTRE, entete, figure, kpi, nombre, note, palette, source, style_carte

p = entete("Activité des feux", "Détections VIIRS retenues après les règles métier de Talend (sources fixes et points hors pays exclus). "
           "Pour savoir où et quand les feux se concentrent, et orienter la prévention.")

det = requete("""SELECT date_jour, annee, mois, zone_code, latitude::float8 AS lat, longitude::float8 AS lon, frp_mw::float8 AS frp,
                        est_nuit, est_confiance_elevee FROM dwh.v_detection_retenue""")
det["date_jour"] = pd.to_datetime(det.date_jour)
annees = sorted(det.annee.unique())
f1, f2, f3 = st.columns([2, 3, 3])
an = f1.selectbox("Année", annees, index=len(annees) - 1)
zs = f2.multiselect("Zones", sorted(det.zone_code.unique()), default=sorted(det.zone_code.unique()), format_func=nom_zone)
per = f3.select_slider("Mois", options=list(range(1, 13)), value=(1, 12),
                       format_func=lambda m: ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."][m - 1])
d = det[(det.annee == an) & det.zone_code.isin(zs) & det.mois.between(*per)]
d0 = det[(det.annee == an - 1) & det.zone_code.isin(zs) & det.mois.between(*per)]
# année en cours : on compare à la même période de l'année précédente (sinon l'écart mélange année partielle et année complète)
maj = etat_donnees()["maj"]
en_cours = maj is not None and an == maj.year
if en_cours:
    d0 = d0[d0.date_jour.dt.strftime("%m%d") <= f"{maj:%m%d}"]
ref0 = f"{an - 1} au {maj:%d/%m}" if en_cours else str(an - 1)


def var(a, b):
    return None if not b else 100 * (a / b - 1)


c = st.columns(4)
kpi(c[0], "Détections retenues", nombre(len(d)), f"{ref0} : {nombre(len(d0))}", accent=True, variation=var(len(d), len(d0)), bon_si_baisse=True)
kpi(c[1], "Jours avec au moins un feu", nombre(d.date_jour.nunique()), f"{ref0} : {nombre(d0.date_jour.nunique())}",
    variation=var(d.date_jour.nunique(), d0.date_jour.nunique()), bon_si_baisse=True)
kpi(c[2], "Puissance radiative médiane", f"{nombre(d.frp.median(), 1)} MW", "par détection (FRP)")
kpi(c[3], "Détections de nuit", f"{nombre(100 * d.est_nuit.mean() if len(d) else 0)} %", "feux actifs après le coucher du soleil")

g1, g2 = st.columns([6, 5])
with g1:
    _, fc = zones_voronoi()
    sel = {"type": "FeatureCollection", "features": [f for f in fc["features"] if f["properties"]["zone"] in zs]}
    pts = d.assign(r=lambda x: 600 + 90 * x.frp.clip(upper=60))
    couches = [pdk.Layer("GeoJsonLayer", sel, filled=False, stroked=True, get_line_color=hex_rgb(p["doux"], 180), line_width_min_pixels=1),
               pdk.Layer("ScatterplotLayer", pts, get_position="[lon, lat]", get_radius="r", radius_min_pixels=2,
                         get_fill_color=hex_rgb(ACCENT, 150), stroked=True, get_line_color=hex_rgb(p["fond"], 200), line_width_min_pixels=0.5,
                         pickable=True)]
    ct = contour_tunisie()
    if ct:
        couches.insert(0, pdk.Layer("GeoJsonLayer", ct, filled=False, stroked=True, get_line_color=hex_rgb(p["doux"], 120), line_width_min_pixels=1))
    st.pydeck_chart(pdk.Deck(layers=couches, map_style=style_carte(), initial_view_state=pdk.ViewState(latitude=36.75, longitude=9.6, zoom=7.2),
                             tooltip={"text": "{zone_code} · FRP {frp} MW"}), height=440)
    source("Taille du point proportionnelle à la puissance radiative (FRP, plafonnée à 60 MW). Contours : zones de rattachement.")
with g2:
    pz = d.groupby("zone_code").agg(n=("frp", "size"), frp=("frp", "sum")).reindex(zs).fillna(0).sort_values("n")
    pz0 = d0.groupby("zone_code").size().reindex(pz.index).fillna(0)
    fig = go.Figure()
    fig.add_trace(go.Bar(y=[nom_zone(z) for z in pz.index], x=pz0, name=str(an - 1), orientation="h", marker=dict(color=NEUTRE, cornerradius=4),
                         hovertemplate=f"{an - 1} : %{{x:.0f}} détections<extra></extra>"))
    fig.add_trace(go.Bar(y=[nom_zone(z) for z in pz.index], x=pz.n, name=str(an), orientation="h", marker=dict(color=ACCENT, cornerradius=4),
                         hovertemplate=f"{an} : %{{x:.0f}} détections<extra></extra>"))
    top = pz.n.idxmax() if len(pz) and pz.n.max() > 0 else None
    part = 100 * pz.n.max() / max(pz.n.sum(), 1)
    fig.update_layout(title=f"{nom_zone(top)} concentre {part:.0f} % des détections" if top else "Détections par zone", barmode="group",
                      bargap=0.3, bargroupgap=0.08, xaxis_title="détections retenues", legend=dict(orientation="h", y=1.08, x=0))
    figure(fig, 440)

# ------------------------------------------------------------------ calendrier
st.markdown("##### Quand les feux surviennent-ils ?")
cal = det[det.zone_code.isin(zs)].assign(sem=lambda x: x.date_jour.dt.isocalendar().week.clip(upper=52)).groupby(["annee", "sem"]).size()
cal = cal.unstack(fill_value=0).reindex(columns=range(1, 53), fill_value=0)
fig = go.Figure(go.Heatmap(z=cal.values, x=list(cal.columns), y=[str(a) for a in cal.index], xgap=2, ygap=2,
                           zmin=0, zmax=max(float(np.quantile(cal.values[cal.values > 0], 0.95)) if (cal.values > 0).any() else 1, 1),
                           colorscale=[[0, p["grille"]], [0.02, "#F3C9A3"], [0.3, "#E28E45"], [0.65, "#BE4F2B"], [1, "#6B1A12"]],
                           colorbar=dict(title="détections<br>par semaine", thickness=10), hovertemplate="%{y}, semaine %{x} : %{z} détections<extra></extra>"))
sem_pic = int(cal.sum().idxmax())


def quand(t):
    return ("début " if t.day <= 10 else "mi-" if t.day <= 20 else "fin ") + MOIS[t.month - 1]


fig.update_layout(title=f"Le pic se situe autour de la semaine {sem_pic} ({quand(pd.Timestamp.fromisocalendar(2025, sem_pic, 1))}), chaque année",
                  xaxis=dict(title="semaine de l'année", dtick=4), yaxis=dict(title=""))
figure(fig, 230)

# ------------------------------------------------------------------ jours critiques
st.markdown("##### Journées les plus intenses de la sélection")
top = (d.groupby(["date_jour", "zone_code"]).agg(detections=("frp", "size"), frp_total_mw=("frp", "sum"), frp_max_mw=("frp", "max"))
       .reset_index().sort_values("frp_total_mw", ascending=False).head(10))
mj = requete("SELECT date_jour, zone_code, tmax_c, humidite_min_pct, vent_max_kmh, probabilite_feu, classe_danger FROM dwh.v_jour_zone")
mj["date_jour"] = pd.to_datetime(mj.date_jour)
top = top.merge(mj, on=["date_jour", "zone_code"], how="left")
st.dataframe(top.assign(date_jour=top.date_jour.dt.strftime("%d/%m/%Y"), zone_code=top.zone_code.map(nom_zone),
                        probabilite_feu=100 * top.probabilite_feu.astype(float)),
             hide_index=True, width="stretch",
             column_config={"date_jour": "Date", "zone_code": "Zone", "detections": "Détections",
                            "frp_total_mw": st.column_config.NumberColumn("FRP totale (MW)", format="%.0f"),
                            "frp_max_mw": st.column_config.NumberColumn("FRP max (MW)", format="%.1f"),
                            "tmax_c": st.column_config.NumberColumn("Tmax (°C)", format="%.1f"),
                            "humidite_min_pct": st.column_config.NumberColumn("Hmin (%)", format="%.0f"),
                            "vent_max_kmh": st.column_config.NumberColumn("Vent (km/h)", format="%.0f"),
                            "probabilite_feu": st.column_config.ProgressColumn("IDF ce jour", format="%.0f %%", min_value=0, max_value=100),
                            "classe_danger": "Classe IDF"})
if len(top):
    k = int(top.classe_danger.isin(["élevé", "très élevé"]).sum()); m2 = int(top.classe_danger.isin(["modéré", "élevé", "très élevé"]).sum())
    note(f"Lecture : sur ces {len(top)} journées, l'IDF avait annoncé un danger <b>élevé ou très élevé</b> pour {k}, "
         f"et au moins <b>modéré</b> pour {m2}.")
