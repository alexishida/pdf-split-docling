@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
set "VENV_PYTHON=%SCRIPT_DIR%.venv\Scripts\python.exe"

if not exist "%VENV_PYTHON%" (
    echo [.venv nao encontrada]
    echo Crie o ambiente com:
    echo   py -3.12 -m venv .venv
    pause
    exit /b 1
)

"%VENV_PYTHON%" "%SCRIPT_DIR%split_pdfs.py" %*
pause
