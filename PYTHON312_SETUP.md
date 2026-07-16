# 🐍 Configuração Python 3.12 - MelhorCarro

## Instalação Python 3.12

### 1. Baixar Python 3.12
📥 **Baixe de**: https://python.org/downloads/

- Escolha **Python 3.12.x** (versão mais recente da série 3.12)
- ⚠️ **IMPORTANTE**: Marque **"Add Python to PATH"** durante a instalação
- ⚠️ **IMPORTANTE**: Marque **"Install py launcher for all users"**

### 2. Verificar Instalação
```cmd
# Verificar se Python 3.12 está disponível
py -3.12 --version

# Deve mostrar: Python 3.12.x
```

### 3. Instalar Dependências
```cmd
# Executar script automático:
install-python312-deps.bat

# Ou manualmente:
py -3.12 -m pip install selenium==4.15.0 pandas==2.1.3 openpyxl==3.1.2
```

### 4. Instalar Firefox + GeckoDriver
- **Firefox**: https://firefox.com
- **GeckoDriver**: https://github.com/mozilla/geckodriver/releases
  - Baixe `geckodriver-v0.33.0-win64.zip`
  - Extraia `geckodriver.exe` para `C:\Windows\System32\`

## 🚀 Executar Aplicação

```cmd
# Na pasta do projeto:
npx vite --host
```

## ✅ Teste Completo

```cmd
# Testar todas as dependências Python 3.12:
py -3.12 -c "
import selenium
import pandas
import openpyxl
from selenium import webdriver
from selenium.webdriver.firefox.options import Options

print('✅ Python 3.12 - Selenium: OK')
print('✅ Python 3.12 - Pandas: OK') 
print('✅ Python 3.12 - Openpyxl: OK')

# Testar Firefox
try:
    options = Options()
    options.headless = True
    driver = webdriver.Firefox(options=options)
    driver.quit()
    print('✅ Python 3.12 - Firefox + GeckoDriver: OK')
except Exception as e:
    print(f'❌ Erro Firefox: {e}')

print('🎉 Python 3.12 configurado com sucesso!')
"
```

## 🎯 Como Usar

1. **Execute**: `npx vite --host`
2. **Acesse**: http://localhost:8080
3. **Configure filtros** (marca: Honda, carroceria: Sedan)
4. **Clique**: "Executar Scraping"
5. **Aguarde**: 1-3 minutos para resultados reais

## 🔧 Troubleshooting

### "py -3.12 não é reconhecido"
- Reinstale Python 3.12 marcando **"Install py launcher for all users"**
- Ou use: `python3.12` ou `python`

### "selenium module not found"
```cmd
# Verificar onde est�� instalado:
py -3.12 -m pip list | findstr selenium

# Reinstalar:
py -3.12 -m pip install --upgrade selenium pandas openpyxl
```

### Sistema detecta versão errada
O backend agora tenta automaticamente:
1. `py -3.12` (Windows Python Launcher)
2. `python3.12` (comando direto)
3. `python3` (fallback)
4. `python` (fallback final)

## 📋 Comandos Úteis

```cmd
# Ver todas as versões Python instaladas:
py -0

# Executar Python 3.12 especificamente:
py -3.12

# Ver pacotes instalados no Python 3.12:
py -3.12 -m pip list

# Atualizar pip no Python 3.12:
py -3.12 -m pip install --upgrade pip
```

Agora o sistema está configurado para usar **Python 3.12** especificamente! 🎉
