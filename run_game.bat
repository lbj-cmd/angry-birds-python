@echo off
cd /d "%~dp0"
echo Activating virtual environment...
call .venv\Scripts\activate.bat
echo Starting Angry Birds game...
cd src
python main.py
pause