@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -m venv .venv
if not exist .venv\Scripts\python.exe goto error
if not exist .venv\ok (
 .venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
 echo ok>.venv\ok
)
.venv\Scripts\python.exe escritorio.py || goto error
exit /b
:error
echo Revisa Python y los pasos en README.md
pause
