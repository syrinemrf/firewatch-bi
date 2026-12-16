@echo off
rem Copie la base locale firewatch_bi vers PostgreSQL en ligne (Neon), en une seule transaction.
rem La chaine de connexion Neon est lue dans D:\FireWatchBI\secrets\neon_url.txt (jamais ecrite dans un script).
setlocal
set /p NEON_URL=<D:\FireWatchBI\secrets\neon_url.txt
set PGBIN=C:\Program Files\PostgreSQL\18\bin
set DUMP=%TEMP%\firewatch_neon.sql
"%PGBIN%\pg_dump.exe" -h localhost -U postgres -d firewatch_bi --clean --if-exists --no-owner --no-privileges -f "%DUMP%"
if errorlevel 1 ( echo ECHEC pg_dump & exit /b 1 )
"%PGBIN%\psql.exe" "%NEON_URL%" --single-transaction -v ON_ERROR_STOP=1 -q -f "%DUMP%"
if errorlevel 1 ( echo ECHEC publication Neon & exit /b 1 )
echo Publication Neon reussie
