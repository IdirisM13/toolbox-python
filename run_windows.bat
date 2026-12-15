@echo off
cd /d "%~dp0"
if not exist .venv py -m venv .venv
call .venv\Scripts\activate.bat
py -m pip install -r requirements.txt
py app.py
pause
