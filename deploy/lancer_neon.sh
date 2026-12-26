#!/bin/bash
# Lance la chaîne Talend J_TEMPS_REEL depuis ce poste sur la base Neon (même commande que GitHub Actions).
# L'adresse Neon est lue dans secrets/neon_url.txt (fichier hors dépôt). Kafka est utilisé si KAFKA_BOOTSTRAP est défini.
cd "$(dirname "$0")/.." || exit 1
RACINE="$(pwd -W 2>/dev/null || pwd)"
eval "$(python - "$RACINE/secrets/neon_url.txt" <<'PY'
import sys, shlex
from urllib.parse import urlparse, unquote
u = urlparse(open(sys.argv[1], encoding="utf-8").read().strip())
for k, v in {"PG_HOTE": u.hostname, "PG_PORT": str(u.port or 5432), "PG_BASE": (u.path or "/neondb").lstrip("/"),
             "PG_UTILISATEUR": unquote(u.username or ""), "PG_MOT_DE_PASSE": unquote(u.password or "")}.items():
    print(f"{k}={shlex.quote(v)}")
PY
)"
D="$RACINE/data"
bash "$RACINE/etl/J_TEMPS_REEL/J_TEMPS_REEL_run.sh" \
  --context_param dossier_nasa="$D/nord" --context_param dossier_meteo="$D/nord" --context_param dossier_geo="$D/raw/geographie" \
  --context_param firewatch_pg_Server="$PG_HOTE" --context_param firewatch_pg_Port="$PG_PORT" --context_param firewatch_pg_Database="$PG_BASE" \
  --context_param firewatch_pg_Schema=public --context_param firewatch_pg_Login="$PG_UTILISATEUR" --context_param firewatch_pg_Password="$PG_MOT_DE_PASSE" \
  --context_param firewatch_pg_AdditionalParams="sslmode=require"
