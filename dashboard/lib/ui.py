"""Charte visuelle FireWatch BI : thème clair par défaut, thème sombre au choix (menu Paramètres de Streamlit).

Règles : une seule couleur d'accent, une échelle de danger ordonnée (5 classes), des titres qui énoncent le constat,
des chiffres alignés, aucune décoration qui ne porte pas d'information.
"""
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

CLASSES = ["très faible", "faible", "modéré", "élevé", "très élevé"]
# échelle ordinale à une teinte (validée : luminance monotone, écarts visibles, extrémité claire >= 2:1 sur fond blanc)
COULEUR_CLASSE = {"très faible": "#E28E45", "faible": "#D46F33", "modéré": "#BE4F2B", "élevé": "#99301F", "très élevé": "#6B1A12"}
# palette catégorielle validée (ordre fixe, jamais recyclé) : une couleur par scénario
SCENARIOS = {"OBS": "#257DE0", "VENT_FORT": "#F47230", "HUMIDE": "#00B894", "CANICULE": "#F2A600", "VENT_TRES_FORT": "#EE7FAC"}
ORDRE_SCENARIOS = ["OBS", "VENT_FORT", "VENT_TRES_FORT", "CANICULE", "HUMIDE"]
ACCENT = "#B4441B"
EAU = "#3B7E8C"
NEUTRE = "#8A9199"


def sombre() -> bool:
    try:
        return st.context.theme.type == "dark"
    except Exception:
        return False


def palette():
    if sombre():
        return dict(fond="#111418", carte="#1A1E24", bord="#2A2F36", texte="#E6E4E0", doux="#9AA1A9", grille="#262B31", accent="#E8774A")
    return dict(fond="#FFFFFF", carte="#FFFFFF", bord="#E3E1DC", texte="#1D2125", doux="#6B7177", grille="#EDEBE7", accent=ACCENT)


def appliquer_theme():
    p = palette()
    pio.templates["fw"] = go.layout.Template(layout=go.Layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, Helvetica, Arial, sans-serif", size=12.5, color=p["texte"]),
        title=dict(font=dict(size=14, color=p["texte"]), x=0, xanchor="left", y=0.98),
        colorway=[p["accent"], EAU, "#E9C46A", NEUTRE, "#8C1C13"],
        xaxis=dict(gridcolor=p["grille"], linecolor=p["bord"], zeroline=False, ticks="", title=dict(font=dict(color=p["doux"], size=12))),
        yaxis=dict(gridcolor=p["grille"], linecolor=p["bord"], zeroline=False, ticks="", title=dict(font=dict(color=p["doux"], size=12))),
        legend=dict(orientation="h", y=-0.2, x=0, font=dict(color=p["doux"])),
        margin=dict(l=8, r=8, t=44, b=8), hoverlabel=dict(bgcolor=p["carte"], bordercolor=p["bord"], font=dict(color=p["texte"]))))
    pio.templates.default = "fw"
    st.markdown(f"""<style>
    .block-container {{padding-top: 1.4rem; padding-bottom: 2.5rem; max-width: 1360px;}}
    h1 {{font-size: 1.65rem !important; font-weight: 650 !important; letter-spacing: -0.015em; margin-bottom: 0 !important;}}
    h2, h3 {{font-weight: 600 !important; letter-spacing: -0.01em;}}
    .fw-sous {{color: {p['doux']}; font-size: .92rem; margin: .25rem 0 1.1rem;}}
    .fw-kpi {{border: 1px solid {p['bord']}; border-radius: 8px; padding: 12px 14px; background: {p['carte']}; min-height: 128px;}}
    .fw-kpi .l {{color: {p['doux']}; font-size: .74rem; text-transform: uppercase; letter-spacing: .05em; font-weight: 600;}}
    .fw-kpi .v {{font-size: 1.6rem; font-weight: 650; line-height: 1.2; margin-top: 4px; font-variant-numeric: tabular-nums;}}
    .fw-kpi .d {{color: {p['doux']}; font-size: .8rem; margin-top: 2px;}}
    .fw-kpi .h {{font-size: .8rem; font-weight: 600; margin-top: 2px;}}
    .fw-kpi.accent {{border-left: 3px solid {p['accent']};}}
    .fw-note {{border-left: 3px solid {p['accent']}; padding: 8px 14px; margin: .2rem 0 1rem; font-size: .93rem; background: {p['carte']};}}
    .fw-decision {{border: 1px solid {p['bord']}; border-radius: 8px; padding: 12px 16px; margin-bottom: .8rem; background: {p['carte']};}}
    .fw-decision .t {{font-size: .74rem; text-transform: uppercase; letter-spacing: .05em; color: {p['doux']}; font-weight: 600;}}
    .fw-pastille {{display:inline-block; white-space: nowrap; padding: 1px 8px; border-radius: 4px; font-size: .78rem; font-weight: 600; color: #fff;}}
    .fw-zone {{border: 1px solid {p['bord']}; border-radius: 8px; padding: 10px 12px; background: {p['carte']}; min-height: 178px;}}
    .fw-zone .n {{font-size: .78rem; color: {p['doux']}; margin-top: -2px;}}
    .fw-zone .z {{font-weight: 650; font-size: .95rem;}}
    .fw-zone .p {{font-size: 1.45rem; font-weight: 650; font-variant-numeric: tabular-nums;}}
    .fw-zone .c {{font-size: .78rem; color: {p['doux']};}}
    .fw-bande {{height: 4px; border-radius: 2px; margin: 6px 0 4px;}}
    .fw-source {{color: {p['doux']}; font-size: .78rem; margin-top: .3rem;}}
    </style>""", unsafe_allow_html=True)
    return p


def entete(titre: str, sous_titre: str):
    p = appliquer_theme()
    st.title(titre)
    st.markdown(f'<div class="fw-sous">{sous_titre}</div>', unsafe_allow_html=True)
    return p


def kpi(col, libelle, valeur, detail="", accent=False, variation=None, bon_si_baisse=False):
    """Tuile KPI ; variation = écart relatif (%) par rapport à une période de référence, coloré selon le sens souhaité."""
    h = ""
    if variation is not None:
        hausse = variation > 0
        mauvais = hausse == bon_si_baisse
        coul = "#8C1C13" if mauvais and abs(variation) >= 1 else ("#2F7D4F" if abs(variation) >= 1 else palette()["doux"])
        h = f'<div class="h" style="color:{coul}">{"+" if hausse else ""}{nombre(variation, 0)} % sur un an</div>'
    col.markdown(f'<div class="fw-kpi{" accent" if accent else ""}"><div class="l">{libelle}</div><div class="v">{valeur}</div>'
                 f'{h}<div class="d">{detail}</div></div>', unsafe_allow_html=True)


def nombre(x, dec=0):
    if x is None:
        return "–"
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    if v != v:
        return "–"
    return f"{v:,.{dec}f}".replace(",", " ").replace(".", ",")


def pct(x, dec=0):
    return "–" if x is None else f"{nombre(100 * float(x), dec)} %"


def note(html: str):
    st.markdown(f'<div class="fw-note">{html}</div>', unsafe_allow_html=True)


def pastille(classe: str) -> str:
    coul = COULEUR_CLASSE.get(classe, NEUTRE)
    texte = "#1D2125" if classe == "très faible" else "#FFFFFF"
    return f'<span class="fw-pastille" style="background:{coul};color:{texte}">{classe}</span>'


def source(texte: str):
    st.markdown(f'<div class="fw-source">{texte}</div>', unsafe_allow_html=True)


def decision(titre: str, html: str):
    st.markdown(f'<div class="fw-decision"><div class="t">{titre}</div><div style="margin-top:4px">{html}</div></div>', unsafe_allow_html=True)


def figure(fig, hauteur=340, **kw):
    fig.update_layout(height=hauteur, **kw)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "locale": "fr"})


def style_carte():
    import pydeck as pdk
    return pdk.map_styles.CARTO_DARK if sombre() else pdk.map_styles.CARTO_LIGHT


JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def date_longue(d) -> str:
    t = __import__("pandas").Timestamp(d)
    return f"{JOURS[t.dayofweek]} {t.day} {MOIS[t.month - 1]}"
