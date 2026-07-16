@echo off
echo 🐍 Instalando dependencias Python 3.12 para scraping...

REM Verificar se Python 3.12 esta instalado
py -3.12 --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 3.12 nao encontrado. Instale Python 3.12:
    echo    https://python.org/downloads/
    echo    ⚠️ IMPORTANTE: Marque "Add Python to PATH" durante a instalacao
    pause
    exit /b 1
)

echo ✅ Python 3.12 encontrado: 
py -3.12 --version

REM Verificar se pip esta disponivel
py -3.12 -m pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip nao encontrado no Python 3.12
    pause
    exit /b 1
)

echo ✅ pip encontrado no Python 3.12: 
py -3.12 -m pip --version

REM Instalar dependencias especificamente no Python 3.12
echo 📦 Instalando selenium, pandas e openpyxl no Python 3.12...
py -3.12 -m pip install selenium==4.15.0 pandas==2.1.3 openpyxl==3.1.2

if errorlevel 1 (
    echo ❌ Erro ao instalar dependencias no Python 3.12
    pause
    exit /b 1
)

REM Verificar se Firefox esta instalado
where firefox >nul 2>&1
if errorlevel 1 (
    echo ⚠️ Firefox nao encontrado. Baixe e instale:
    echo    https://firefox.com
) else (
    echo ✅ Firefox encontrado
)

REM Verificar geckodriver
where geckodriver >nul 2>&1
if errorlevel 1 (
    echo ⚠️ GeckoDriver nao encontrado.
    echo 📋 Para instalar manualmente:
    echo    1. Baixe de: https://github.com/mozilla/geckodriver/releases
    echo    2. Extraia geckodriver.exe
    echo    3. Adicione ao PATH do Windows ou coloque na pasta C:\Windows\System32\
) else (
    echo ✅ GeckoDriver encontrado: 
    geckodriver --version | findstr "geckodriver"
)

REM Testar instalacao Python 3.12
echo 🧪 Testando instalacao das bibliotecas no Python 3.12...
py -3.12 -c "
try:
    import selenium
    import pandas  
    import openpyxl
    print('✅ Todas as dependencias estao instaladas no Python 3.12!')
except ImportError as e:
    print(f'❌ Erro: {e}')
    exit(1)
"

if errorlevel 1 (
    echo ❌ Erro ao importar bibliotecas no Python 3.12
    pause
    exit /b 1
)

echo.
echo 🎉 Instalacao Python 3.12 concluida!
echo 📋 Para usar o scraping:
echo    1. Execute: npx vite --host
echo    2. Acesse a aplicacao web
echo    3. Configure os filtros
echo    4. Clique em 'Executar Scraping'
echo.
echo 🐍 Sistema configurado para usar Python 3.12
echo.
pause
