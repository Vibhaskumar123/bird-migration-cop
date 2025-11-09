@echo off
setlocal enableextensions enabledelayedexpansion

REM Detect venv
if not exist .venv (
  echo Creating virtual environment...
  py -3 -m venv .venv
)

REM Use venv python
set PYTHON=.venv\Scripts\python.exe
set PIP=.venv\Scripts\pip.exe

echo Upgrading pip...
"%PYTHON%" -m pip install --upgrade pip >nul 2>&1

echo Installing dependencies...
"%PYTHON%" -m pip install -r requirements.txt || exit /b 1

echo Running tracker.py...
"%PYTHON%" tracker.py || exit /b 1

echo Outputs written to observations\
endlocal

