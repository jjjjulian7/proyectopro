@echo off
cd /d "%~dp0"

set "CLAVE="
if not exist "api_key.txt" if "%GEMINI_API_KEY%"=="" set /p "CLAVE=Pega tu API key de Gemini (o Enter para seguir sin IA): "
if defined CLAVE echo %CLAVE%> api_key.txt

set "PY=python"
where py >nul 2>nul && set "PY=py"
for %%f in ("%LocalAppData%\Programs\Python\Python3*\python.exe") do set "PY=%%f"
for %%f in ("%UserProfile%\.local\bin\python3*.exe") do set "PY=%%f"

start "" "%PY%" Main_admin.py
timeout /t 2 >nul
start "" "%PY%" Main_interfaz.py
