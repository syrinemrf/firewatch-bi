"""Transforme le secret NEON_URL (postgresql://utilisateur:motdepasse@hote/base?...) en paramètres de contexte Talend.

Les valeurs sont écrites dans $GITHUB_ENV ; le mot de passe est masqué dans les journaux GitHub Actions.
"""
import os
import sys
from urllib.parse import unquote, urlparse

url = os.environ.get("NEON_URL", "").strip()
if not url:
    sys.exit("Secret NEON_URL absent : ajoutez-le dans Settings > Secrets and variables > Actions.")
u = urlparse(url)
mot_de_passe = unquote(u.password or "")
print(f"::add-mask::{mot_de_passe}")
valeurs = {
    "PG_HOTE": u.hostname,
    "PG_PORT": str(u.port or 5432),
    "PG_BASE": (u.path or "/neondb").lstrip("/"),
    "PG_UTILISATEUR": unquote(u.username or ""),
    "PG_MOT_DE_PASSE": mot_de_passe,
}
with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as f:
    for k, v in valeurs.items():
        f.write(f"{k}={v}\n")
print(f"Base cible : {valeurs['PG_HOTE']} / {valeurs['PG_BASE']}")
