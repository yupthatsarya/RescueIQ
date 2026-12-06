@echo off
cd /d "%~dp0"
if exist C:\msys64\ucrt64\bin\gcc.exe set "PATH=C:\msys64\ucrt64\bin;%PATH%"
gcc -std=c11 -Wall -Wextra core\dispatch.c -o dispatch.exe || exit /b 1
python -m venv .venv || exit /b 1
.venv\Scripts\python -m pip install -r requirements.txt || exit /b 1
start "" http://localhost:5050
.venv\Scripts\python app.py
