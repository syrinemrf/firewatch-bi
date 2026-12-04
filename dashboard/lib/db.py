"""Accès à l'entrepôt FireWatch BI : le tableau de bord ne lit que les vues dwh.v_* et les tables de faits/ops."""
import os

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text


def _url() -> str:
    try:
        if "db_url" in st.secrets:
            return st.secrets["db_url"]
    except Exception:
        pass
    return os.environ.get("FIREWATCH_DB_URL", "postgresql+psycopg2://postgres@localhost:5432/firewatch_bi")


@st.cache_resource(show_spinner=False)
def moteur():
    return create_engine(_url(), pool_pre_ping=True, pool_recycle=300)


@st.cache_data(ttl=60, show_spinner=False)
def requete(sql: str, **params) -> pd.DataFrame:
    with moteur().connect() as c:
        return pd.read_sql(text(sql), c, params=params)


def valeur(sql: str, **params):
    df = requete(sql, **params)
    return None if df.empty else df.iloc[0, 0]
