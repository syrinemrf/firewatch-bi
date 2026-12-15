"""État de fraîcheur des données : un décideur ne doit jamais lire des données périmées comme si elles étaient actuelles.

Trois niveaux, calculés une seule fois et partagés par toutes les pages :
  ok      : la chaîne a tourné il y a moins de 6 h et la météo couvre aujourd'hui ;
  retard  : dernière exécution réussie il y a 6 à 48 h (la tâche planifiée tourne toutes les 30 min) ;
  perime  : plus de 48 h, ou aucune donnée pour aujourd'hui : les pages de décision le disent en tête.
"""
import pandas as pd
import streamlit as st

from lib.db import requete

SEUIL_RETARD_H = 6
SEUIL_PERIME_H = 48


@st.cache_data(ttl=60, show_spinner=False)
def etat_donnees() -> dict:
    f = requete("SELECT derniere_maj_reussie, derniere_detection, derniere_reanalyse, nb_lots_en_echec FROM dwh.v_fraicheur").iloc[0]
    c = requete("""SELECT max(date_jour) AS fin_meteo, max(date_jour) FILTER (WHERE statut_meteo <> 'PREVISION') AS fin_observee
                   FROM dwh.v_jour_zone""").iloc[0]
    maintenant = pd.Timestamp.now(tz="UTC")
    aujourdhui = pd.Timestamp.now(tz="Africa/Tunis").date()
    maj = pd.Timestamp(f.derniere_maj_reussie).tz_convert("UTC") if pd.notna(f.derniere_maj_reussie) else None
    age_h = (maintenant - maj).total_seconds() / 3600 if maj is not None else float("inf")
    fin_meteo = pd.Timestamp(c.fin_meteo).date() if pd.notna(c.fin_meteo) else None
    couvre = fin_meteo is not None and fin_meteo >= aujourdhui
    if age_h <= SEUIL_RETARD_H and couvre:
        niveau = "ok"
    elif age_h <= SEUIL_PERIME_H and couvre:
        niveau = "retard"
    else:
        niveau = "perime"
    det = pd.Timestamp(f.derniere_detection).tz_convert("UTC") if pd.notna(f.derniere_detection) else None
    return dict(niveau=niveau, age_h=age_h, maj=maj, aujourdhui=aujourdhui, fin_meteo=fin_meteo, couvre_aujourdhui=couvre,
                derniere_detection=det, jours_sans_feu=(maintenant - det).days if det is not None else None,
                derniere_reanalyse=pd.Timestamp(f.derniere_reanalyse).date() if pd.notna(f.derniere_reanalyse) else None,
                lots_en_echec=int(f.nb_lots_en_echec or 0))


def duree(h: float) -> str:
    if h == float("inf"):
        return "jamais"
    if h < 1:
        return f"{max(1, round(h * 60))} min"
    if h < 48:
        return f"{h:.0f} h"
    return f"{h / 24:.0f} jours"


def libelle_etat(e: dict) -> tuple[str, str]:
    """(texte court, couleur) pour la barre latérale et les tuiles."""
    if e["niveau"] == "ok":
        return f"à jour (il y a {duree(e['age_h'])})", "#2F7D4F"
    if e["niveau"] == "retard":
        return f"en retard (il y a {duree(e['age_h'])})", "#B7791F"
    return f"périmées (il y a {duree(e['age_h'])})", "#8C1C13"


def bandeau(e: dict | None = None, contexte: str = "décider"):
    """Bandeau en tête de page quand les données ne sont pas à jour ; ne montre rien si tout va bien."""
    e = e or etat_donnees()
    if e["niveau"] == "ok":
        return
    maj = f"{e['maj']:%d/%m/%Y à %H:%M} UTC" if e["maj"] is not None else "inconnue"
    if e["niveau"] == "retard":
        st.warning(f"**Données en retard.** Dernière mise à jour réussie le {maj} (il y a {duree(e['age_h'])}). "
                   "La chaîne temps réel devrait tourner toutes les 30 minutes : les feux apparus depuis ne sont peut-être pas affichés.",
                   icon=":material/schedule:")
        return
    morceaux = [f"Dernière mise à jour réussie le {maj}, il y a {duree(e['age_h'])}."]
    if not e["couvre_aujourdhui"] and e["fin_meteo"] is not None:
        morceaux.append(f"Aucune prévision pour aujourd'hui : la météo s'arrête au {e['fin_meteo']:%d/%m/%Y}.")
    st.error(f"**Données périmées : ne pas s'en servir pour {contexte}.** " + " ".join(morceaux) +
             " Relancer la chaîne (deploy\\lancer_temps_reel.bat) ou vérifier la tâche planifiée « FireWatchBI_temps_reel ».",
             icon=":material/error:")
