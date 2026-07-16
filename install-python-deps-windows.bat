@echo off
echo 🐍 Instalando dependencias Python para scraping no Windows...

REM Verificar se Python esta instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python nao encontrado. Instale Python primeiro:
    echo    https://python.org/downloads/
    echo    ⚠️ IMPORTANTE: Marque "Add Python to PATH" durante a instalacao
    pause
    exit /b 1
)

echo ✅ Python encontrado: 
python --version

REM Verificar se pip esta disponivel
python -m pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip nao encontrado. Reinstale Python com pip incluso.
    pause
    exit /b 1
)

echo ✅ pip encontrado: 
python -m pip --version

REM Instalar dependencias
echo 📦 Instalando selenium, pandas e openpyxl...
python -m pip install selenium==4.15.0 pandas==2.1.3 openpyxl==3.1.2

if errorlevel 1 (
    echo ❌ Erro ao instalar dependencias Python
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
    echo    3. Adicione ao PATH do Windows ou coloque na pasta do Python
    echo    4. Ou coloque na pasta C:\Windows\System32\
) else (
    echo ✅ GeckoDriver encontrado: 
    geckodriver --version | findstr "geckodriver"
)

REM Testar instalacao Python
echo 🧪 Testando instalacao das bibliotecas...
python -c "
try:
    import selenium
    import pandas  
    import openpyxl
    print('✅ Todas as dependencias Python estao instaladas!')
except ImportError as e:
    print(f'❌ Erro: {e}')
    exit(1)
"

if errorlevel 1 (
    echo ❌ Erro ao importar bibliotecas
    pause
    exit /b 1
)

echo.
echo 🎉 Instalacao concluida!
echo 📋 Para usar o scraping:
echo    1. Execute: npm run dev
echo    2. Acesse a aplicacao web
echo    3. Configure os filtros
echo    4. Clique em 'Executar Scraping'
echo.
echo ⚠️ Se der erro de geckodriver, baixe de:
echo    https://github.com/mozilla/geckodriver/releases
echo    E adicione ao PATH do Windows
echo.
pause
