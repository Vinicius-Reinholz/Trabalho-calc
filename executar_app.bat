@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
    echo Python nao foi encontrado. Instale o Python 3.11 ou superior e marque a opcao Add Python to PATH.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Criando ambiente virtual...
    py -m venv .venv
    if errorlevel 1 goto :erro
)

call ".venv\Scripts\activate.bat"

python -c "import streamlit, numpy, pandas, plotly, sympy, scipy" >nul 2>nul
if errorlevel 1 (
    echo Instalando dependencias...
    python -m pip install --upgrade pip
    if errorlevel 1 goto :erro
    pip install -r requirements.txt
    if errorlevel 1 goto :erro
)

echo Abrindo a aplicacao...
streamlit run app.py
exit /b 0

:erro
echo.
echo Ocorreu um erro durante a configuracao.
pause
exit /b 1
