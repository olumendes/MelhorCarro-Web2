#!/bin/bash

echo "🐍 Instalando dependências Python para scraping..."

# Verificar se Python3 está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 não encontrado. Instale Python3 primeiro."
    exit 1
fi

# Verificar se pip está instalado
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 não encontrado. Instale pip3 primeiro."
    exit 1
fi

# Instalar dependências
echo "📦 Instalando selenium, pandas e openpyxl..."
pip3 install selenium==4.15.0 pandas==2.1.3 openpyxl==3.1.2

# Verificar se Firefox está instalado
if ! command -v firefox &> /dev/null; then
    echo "⚠️ Firefox não encontrado. Instale Firefox para o scraping funcionar."
    echo "   Ubuntu/Debian: sudo apt install firefox"
    echo "   macOS: brew install firefox"
    echo "   Windows: Baixe de https://firefox.com"
fi

# Verificar se geckodriver está instalado
if ! command -v geckodriver &> /dev/null; then
    echo "⚠️ GeckoDriver não encontrado. Instalando..."
    
    # Detectar sistema operacional
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        wget -q https://github.com/mozilla/geckodriver/releases/download/v0.33.0/geckodriver-v0.33.0-linux64.tar.gz
        tar -xzf geckodriver-v0.33.0-linux64.tar.gz
        sudo mv geckodriver /usr/local/bin/
        sudo chmod +x /usr/local/bin/geckodriver
        rm geckodriver-v0.33.0-linux64.tar.gz
        echo "✅ GeckoDriver instalado em /usr/local/bin/"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            brew install geckodriver
            echo "✅ GeckoDriver instalado via Homebrew"
        else
            echo "⚠️ Homebrew não encontrado. Instale manualmente:"
            echo "   https://github.com/mozilla/geckodriver/releases"
        fi
    else
        echo "⚠️ Sistema não suportado para instalação automática do GeckoDriver."
        echo "   Baixe manualmente de: https://github.com/mozilla/geckodriver/releases"
        echo "   E adicione ao PATH do sistema."
    fi
fi

# Testar instalação
echo "🧪 Testando instalação..."
python3 -c "
try:
    import selenium
    import pandas
    import openpyxl
    print('✅ Todas as dependências Python estão instaladas!')
except ImportError as e:
    print(f'❌ Erro: {e}')
    exit(1)
"

# Testar geckodriver
if command -v geckodriver &> /dev/null; then
    echo "✅ GeckoDriver está disponível: $(geckodriver --version | head -1)"
else
    echo "❌ GeckoDriver não está no PATH"
fi

echo ""
echo "🎉 Instalação concluída!"
echo "📋 Para usar o scraping:"
echo "   1. Execute: npm run dev"
echo "   2. Acesse a aplicação web"
echo "   3. Configure os filtros"
echo "   4. Clique em 'Executar Scraping'"
