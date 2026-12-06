@echo off
setlocal
cd /d "%~dp0"
title Ambiente Feliz - Gerador de MP3

where py >nul 2>nul
if errorlevel 1 (
    echo Python Launcher nao encontrado.
    echo Instale Python 3.11 em https://www.python.org/downloads/
    echo Marque a opcao Add Python to PATH durante a instalacao.
    pause
    exit /b 1
)

py -3.11 --version >nul 2>nul
if errorlevel 1 (
    echo Python 3.11 nao encontrado.
    echo Instale Python 3.11 em https://www.python.org/downloads/
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Criando ambiente do projeto...
    py -3.11 -m venv .venv
    if errorlevel 1 goto erro
)

call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
if errorlevel 1 goto erro

echo Instalando bibliotecas. Na primeira vez pode demorar.
python -m pip install -r requirements.txt
if errorlevel 1 goto erro

echo.
echo Abrindo o Ambiente Feliz no navegador...
python app.py
if errorlevel 1 goto erro
goto fim

:erro
echo.
echo A instalacao ou execucao apresentou um erro.
pause

:fim
endlocal
