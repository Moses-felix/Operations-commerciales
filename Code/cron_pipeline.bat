@echo off
rem ======================================================================
rem  Cron Tableau - mise a jour des donnees du projet "Operations commerciales"
rem  1. execute le notebook Mise_a_jour_donnees_Pipeline.ipynb avec le venv
rem     -> ecrit Pipeline_commercial.xlsx + csv dans "Data Source" (sauvegarde avant)
rem  2. met a jour les extraits DANS le classeur .twbx (actualiser_twbx.py)
rem  3. copie "Data Source" dans OneDrive\Fichier_Tableau\<projet>\Data Source
rem     (Sauvegardes exclu)
rem  Journal : log_pipeline.txt (dans ce dossier Code)
rem  Option  : --simulation  (calcule et controle sans rien ecrire)
rem  Code retour : 0 = OK, 1 = erreur notebook, 2 = erreur extraits, 3 = erreur copie OneDrive
rem ======================================================================
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"

rem ---- A ADAPTER -------------------------------------------------------
set "PYTHON=D:\A_PROJET\.venv\Scripts\python.exe"
set "DOSSIER_ONEDRIVE=Fichier_Tableau"
rem ----------------------------------------------------------------------

set "NOTEBOOK=Mise_a_jour_donnees_Pipeline.ipynb"
set "DOSSIER_DONNEES=Data Source"
set "JOURNAL=%~dp0log_pipeline.txt"

for %%I in ("%~dp0..") do set "PROJET_DIR=%%~fI"
for %%I in ("%PROJET_DIR%") do set "PROJET=%%~nxI"
set "DONNEES=%PROJET_DIR%\%DOSSIER_DONNEES%"
set "CLASSEUR=%PROJET_DIR%\Operations_commerciales_GTM_FR.twbx"
if not defined OneDrive set "OneDrive=%USERPROFILE%\OneDrive"
set "MIROIR=%OneDrive%\%DOSSIER_ONEDRIVE%\%PROJET%\%DOSSIER_DONNEES%"

rem 1. donnees
"%PYTHON%" run_notebook.py "%NOTEBOOK%" --set "DOSSIER_SOURCE=%DONNEES%" %* >> "%JOURNAL%" 2>&1
if errorlevel 1 (
    echo [ECHEC] notebook en erreur : suite annulee>> "%JOURNAL%"
    exit /b 1
)
echo %* | find /i "--simulation" >nul && (
    echo [SIMULATION] aucune ecriture : extraits et copie OneDrive ignores>> "%JOURNAL%"
    exit /b 0
)

rem 2. extraits du classeur Tableau (ignore si le classeur est ouvert)
"%PYTHON%" actualiser_twbx.py "%CLASSEUR%" "%DONNEES%\Pipeline_commercial.xlsx" >> "%JOURNAL%" 2>&1
if errorlevel 1 (
    echo [ATTENTION] extraits non mis a jour : classeur ouvert ou erreur ^(voir ci-dessus^)>> "%JOURNAL%"
    set "CODE=2"
)

rem 3. copie OneDrive
robocopy "%DONNEES%" "%MIROIR%" /E /XD Sauvegardes /R:2 /W:5 /NP /NJH /NDL /NFL >> "%JOURNAL%" 2>&1
if errorlevel 8 (
    echo [ECHEC] copie vers OneDrive : %MIROIR%>> "%JOURNAL%"
    exit /b 3
)
echo [OK] donnees copiees dans %MIROIR%>> "%JOURNAL%"
echo Etape suivante : ouvrez le classeur dans Tableau et republiez sur Tableau Public.>> "%JOURNAL%"
echo.>> "%JOURNAL%"
if defined CODE exit /b %CODE%
exit /b 0
