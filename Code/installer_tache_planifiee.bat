@echo off
rem ======================================================================
rem  Cree (ou remplace) la tache planifiee Windows qui lance cron_pipeline.bat
rem  chaque jour a 00:15. A executer une seule fois (clic droit > Executer).
rem  Pour supprimer la tache : schtasks /Delete /TN "Tableau - Pipeline commercial" /F
rem  Pour la lancer tout de suite : schtasks /Run /TN "Tableau - Pipeline commercial"
rem ======================================================================
setlocal
set "TACHE=Tableau - Pipeline commercial"
set "SCRIPT=%~dp0cron_pipeline.bat"
schtasks /Create /TN "%TACHE%" /TR "\"%SCRIPT%\"" /SC DAILY /ST 08:00 /F
if errorlevel 1 (
    echo Echec de la creation de la tache.
) else (
    echo Tache "%TACHE%" creee : tous les jours a 08:00.
    echo Journal : %~dp0log_pipeline.txt
)
pause
