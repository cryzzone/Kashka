@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set "PYTHONUTF8=1"
if exist ".venv\Scripts\python.exe" goto setup
py -3.11 -m venv .venv
if errorlevel 1 goto python_error
:setup
".venv\Scripts\python.exe" -B setup_kashka.py
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -B bot.py %*
if errorlevel 1 goto failed
pause
exit /b 0
:python_error
echo Install Python 3.11 x64 with Python Launcher. See README.md.
:failed
pause
exit /b 1
