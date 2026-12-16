@echo off
rem FireWatch BI : execution planifiee de la chaine temps reel (Talend) puis publication vers Neon
setlocal
set LOG=D:\FireWatchBI\deploy\journal_temps_reel.log
echo ==== %date% %time% ==== >> "%LOG%"
cd /d D:\FireWatchBI\deploy\J_TEMPS_REEL
call "D:\FireWatchBI\deploy\J_TEMPS_REEL\J_TEMPS_REEL_run.bat" >> "%LOG%" 2>&1
if errorlevel 1 (
  echo ECHEC de la chaine Talend : base en ligne non modifiee >> "%LOG%"
  exit /b 1
)
if exist D:\FireWatchBI\secrets\neon_url.txt call D:\FireWatchBI\deploy\publier_neon.bat >> "%LOG%" 2>&1
echo fin %time% >> "%LOG%"
