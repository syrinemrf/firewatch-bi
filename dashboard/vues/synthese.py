import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib.db import requete
from lib.etat import bandeau, etat_donnees
from lib.geo import NOMS_ZONES, nom_zone
from lib.idf import carte_zones, previsions
from lib.ui import ACCENT, NEUTRE, date_longue, COULEUR_CLASSE, decision, entete, figure, kpi, nombre, pastille, source

e = etat_donnees()
df, ref = previsions()
perime = e["niveau"] == "perime"
titre = (f"Synthèse du {pd.Timestamp(ref):%d/%m/%Y}" if ref == e["aujourdhui"]
         else f"Synthèse : dernières données disponibles ({pd.Timestamp(ref):%d/%m/%Y})")
p = entete(titre, "Danger de feu attendu par zone dans les prochains jours, feux en cours et bilan de l'année. "
                  "Une page pour décider où porter la surveillance.")
bandeau(e)

jours = sorted(d for d in df.date_jour.unique() if d >= ref)[:4]
demain = jours[1] if len(jours) > 1 else jours[0]
horizon = df[df.date_jour.isin(jours)]
dj = df[df.date_jour == demain].sort_values("p", ascending=False)

# ------------------------------------------------------------------ décision du jour
act = requete("""SELECT count(*) FILTER (WHERE observation_utc > now() - interval '24 hours') AS n24,
                        count(*) FILTER (WHERE observation_utc > now() - interval '7 days')   AS n7
                 FROM dwh.v_detection_retenue""").iloc[0]
alerte = horizon[horizon.classe_danger.isin(["élevé", "très élevé"])]
if perime:
    decision("Décision recommandée", "<b>Aucune recommandation possible : les données ne sont pas à jour</b> (voir le bandeau rouge). "
             f"Les éléments ci-dessous décrivent la situation connue au {pd.Timestamp(ref):%d/%m/%Y}, pas celle d'aujourd'hui.")
else:
    morceaux = []
    if act.n24:
        z24 = requete("""SELECT zone_code, count(*) AS n FROM dwh.v_detection_retenue WHERE observation_utc > now() - interval '24 hours'
                         GROUP BY 1 ORDER BY 2 DESC""")
        morceaux.append(f"<b>{int(act.n24)} feu(x) détecté(s) ces dernières 24 h</b>, surtout en <b>{nom_zone(z24.zone_code.iloc[0])}</b> : "
                        "faire vérifier sur place et prévenir la protection civile du secteur.")
    if len(alerte):
        zs = alerte.sort_values("p", ascending=False).drop_duplicates("zone_code")
        liste = ", ".join(f"<b>{nom_zone(r.zone_code)}</b> ({r.classe_danger} le {pd.Timestamp(r.date_jour):%d/%m}, {r.facteur_principal})"
                          for r in zs.itertuples())
        morceaux.append(f"Renforcer la surveillance et pré-positionner les moyens de première intervention dans : {liste}.")
    elif len(dj):
        tete = dj.iloc[0]
        quand = "demain" if demain != ref else "aujourd'hui"
        morceaux.append(f"Aucun niveau élevé prévu d'ici le {pd.Timestamp(jours[-1]):%d/%m} : surveillance normale. Zone à suivre en priorité "
                        f"{quand} : <b>{nom_zone(tete.zone_code)}</b>, probabilité {tete.p * 100:.0f} % ({tete.classe_danger}, "
                        f"facteur principal : {tete.facteur_principal}).")
    if not act.n24 and e["jours_sans_feu"]:
        morceaux.append(f"Aucun feu détecté depuis le {e['derniere_detection']:%d/%m/%Y} ({e['jours_sans_feu']} jours).")
    decision("Décision recommandée", " ".join(morceaux))

# ------------------------------------------------------------------ tuiles par zone (les 6 zones, même si une prévision manque)
st.markdown(f"##### Danger prévu {date_longue(demain)}")
cols = st.columns(6)
info = dj.set_index("zone_code")
for c, z in zip(cols, sorted(NOMS_ZONES)):
    if z not in info.index:
        c.markdown(f'<div class="fw-zone"><div class="z">{z}</div><div class="n">{NOMS_ZONES[z]}</div>'
                   f'<div class="p" style="color:{NEUTRE}">–</div><div class="c">prévision indisponible ce jour : donnée météo absente '
                   f'ou rejetée au contrôle (voir Qualité des données)</div></div>', unsafe_allow_html=True)
        continue
    r = info.loc[z]
    suite = df[(df.zone_code == z) & df.date_jour.isin(jours)].set_index("date_jour")
    bande = "".join(
        f'<span title="{pd.Timestamp(d):%d/%m} : {suite.loc[d, "classe_danger"] if d in suite.index else "indisponible"}" '
        f'style="display:inline-block;width:22%;height:6px;margin-right:3%;border-radius:2px;'
        f'background:{COULEUR_CLASSE.get(suite.loc[d, "classe_danger"], NEUTRE) if d in suite.index else p["grille"]}"></span>'
        for d in jours)
    c.markdown(f'<div class="fw-zone"><div class="z">{z}</div><div class="n">{NOMS_ZONES[z]}</div><div class="p">{r.p * 100:.0f} %</div>'
               f'{pastille(r.classe_danger)}<div class="c" style="margin-top:6px">facteur : {r.facteur_principal}</div>'
               f'<div style="margin-top:8px">{bande}</div><div class="c">{" · ".join(f"{pd.Timestamp(d):%d/%m}" for d in jours)}</div></div>',
               unsafe_allow_html=True)
source("Probabilité qu'au moins un feu soit détecté dans la zone ce jour-là (Indice de Danger FireWatch, calculé dans Talend). "
       "La barre montre la classe des jours suivants. Seuils : faible 5 %, modéré 15 %, élevé 30 %, très élevé 50 %.")

# ------------------------------------------------------------------ bilan de l'année, même période, arrêté à la dernière donnée
annee = pd.Timestamp(ref).year
arret = min(pd.Timestamp(ref), pd.Timestamp(e["maj"].date())) if e["maj"] is not None else pd.Timestamp(ref)
if arret.year != annee:
    arret = pd.Timestamp(year=annee, month=12, day=31)
mmdd = f"{arret:%m%d}"
cumul = requete("""SELECT annee, count(*) AS n_periode, coalesce(sum(frp_mw), 0)::float8 AS frp_periode
                   FROM dwh.v_detection_retenue WHERE to_char(date_jour, 'MMDD') <= :mmdd GROUP BY annee""", mmdd=mmdd)
jz = requete("""SELECT annee, count(*) FILTER (WHERE jour_avec_feu) AS jours_feu,
                       count(*) FILTER (WHERE classe_danger IN ('élevé', 'très élevé')) AS jours_danger
                FROM dwh.v_jour_zone WHERE statut_meteo <> 'PREVISION' AND to_char(date_jour, 'MMDD') <= :mmdd
                GROUP BY annee""", mmdd=mmdd)
ans = [annee - 1, annee]
cu = cumul.set_index("annee").reindex(ans).fillna(0)
ja = jz.set_index("annee").reindex(ans).fillna(0)


def var(t, col):
    return None if not t.loc[annee - 1, col] else 100 * (t.loc[annee, col] / t.loc[annee - 1, col] - 1)


st.markdown(f"##### Bilan {annee} au {arret:%d/%m}, comparé à la même période de {annee - 1}")
c = st.columns(4)
kpi(c[0], "Feux détectés", nombre(cu.loc[annee, "n_periode"]),
    f"{annee - 1} : {nombre(cu.loc[annee - 1, 'n_periode'])} · détections VIIRS retenues",
    accent=True, variation=var(cu, "n_periode"), bon_si_baisse=True)
kpi(c[1], "Puissance radiative cumulée", f"{nombre(cu.loc[annee, 'frp_periode'] / 1000, 1)} GW",
    f"{annee - 1} : {nombre(cu.loc[annee - 1, 'frp_periode'] / 1000, 1)} GW · proxy de l'intensité",
    variation=var(cu, "frp_periode"), bon_si_baisse=True)
kpi(c[2], "Jours-zone avec feu", nombre(ja.loc[annee, "jours_feu"]),
    f"{annee - 1} : {nombre(ja.loc[annee - 1, 'jours_feu'])} · sur 6 zones",
    variation=var(ja, "jours_feu"), bon_si_baisse=True)
kpi(c[3], "Jours-zone en danger élevé", nombre(ja.loc[annee, "jours_danger"]),
    f"{annee - 1} : {nombre(ja.loc[annee - 1, 'jours_danger'])} · classes élevé et très élevé",
    variation=var(ja, "jours_danger"), bon_si_baisse=True)
debut_nrt = requete("SELECT min(date_jour) AS d FROM dwh.v_detection_retenue WHERE annee = :a AND flux_origine = 'NRT'", a=annee).iloc[0].d
if debut_nrt is not None:
    source(f"Les détections {annee} viennent de l'archive NASA consolidée jusqu'au {pd.Timestamp(debut_nrt) - pd.Timedelta(days=1):%d/%m}, "
           f"puis du flux temps réel, dont le type de source est déduit par la règle R9 : la comparaison avec {annee - 1} "
           "(entièrement consolidée) est indicative.")

# ------------------------------------------------------------------ carte + saisonnalité
g1, g2 = st.columns([5, 6])
with g1:
    st.markdown(f"##### Carte du danger le {pd.Timestamp(demain):%d/%m} et feux des 7 derniers jours")
    pts = requete("""SELECT latitude::float8 AS lat, longitude::float8 AS lon FROM dwh.v_detection_retenue
                     WHERE observation_utc > now() - interval '7 days'""")
    carte_zones(dj, pts, hauteur=400)
    source(f"Points : {len(pts)} détection(s) retenue(s) sur les 7 derniers jours. "
           "Zones : cellules de rattachement des détections aux 6 points d'analyse météo.")
with g2:
    m = requete("SELECT annee, mois, count(*) AS n FROM dwh.v_detection_retenue GROUP BY 1, 2 ORDER BY 1, 2")
    piv = m.pivot(index="mois", columns="annee", values="n").reindex(range(1, 13)).fillna(0)
    mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
    fig = go.Figure()
    annees = sorted(piv.columns)
    gris = [p["grille"], "#B9BEC4", "#8A9199"]
    for i, a in enumerate(annees):
        actuelle = a == annee
        y = piv[a].where(~((piv.index > arret.month) & actuelle))
        fig.add_trace(go.Scatter(x=mois, y=y, name=str(a), mode="lines+markers" if actuelle else "lines",
                                 line=dict(color=ACCENT if actuelle else gris[min(i + 1, 2)], width=2.5 if actuelle else 2),
                                 marker=dict(size=8), hovertemplate=f"{a} · %{{x}} : %{{y:.0f}} détections<extra></extra>"))
    titre_s = "Les feux se concentrent de juin à septembre"
    if annee in piv.columns and piv[annee].max() > 0:
        titre_s += f" ; {annee} culmine en {mois[int(piv[annee].idxmax()) - 1]}"
    fig.update_layout(title=titre_s, yaxis_title="détections retenues par mois", legend=dict(orientation="h", y=1.08, x=0))
    figure(fig, 400)
