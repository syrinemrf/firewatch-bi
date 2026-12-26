@echo off
rem FireWatch BI : lance une fois la chaine temps reel (Talend) depuis ce poste, directement sur la base Neon.
rem L'automatisation reguliere est assuree par GitHub Actions (.github/workflows/temps_reel.yml) : ce script sert
rem aux demonstrations et au depannage. Kafka est utilise si la variable KAFKA_BOOTSTRAP est definie
rem (docker compose -f deploy\docker-compose.yml up -d, puis set KAFKA_BOOTSTRAP=localhost:9092).
setlocal
cd /d "%~dp0.."
"C:\Program Files\Git\bin\bash.exe" deploy/lancer_neon.sh
pause
