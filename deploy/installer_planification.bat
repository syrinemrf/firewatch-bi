@echo off
rem A lancer une seule fois (double-clic) : execute la chaine temps reel toutes les 30 minutes.
schtasks /Create /SC MINUTE /MO 30 /TN "FireWatchBI_temps_reel" /TR "D:\FireWatchBI\deploy\lancer_temps_reel.bat" /F
echo.
echo Tache planifiee creee. Pour larreter : schtasks /Delete /TN "FireWatchBI_temps_reel" /F
pause
