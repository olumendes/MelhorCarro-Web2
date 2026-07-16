# 🪟 Configuração Windows - MelhorCarro

## Pré-requisitos Obrigatórios

### 1. Python 3.8+
📥 **Baixe de**: https://python.org/downloads/

⚠️ **IMPORTANTE**: Durante a instalação, marque **"Add Python to PATH"**

![Python PATH](https://docs.python.org/3/_images/win_installer.png)

### 2. Firefox
📥 **Baixe de**: https://firefox.com

### 3. GeckoDriver
📥 **Baixe de**: https://github.com/mozilla/geckodriver/releases

**Passos:**
1. Baixe `geckodriver-v0.33.0-win64.zip` (ou versão mais recente)
2. Extraia `geckodriver.exe`
3. **Opção A**: Coloque em `C:\Windows\System32\`
4. **Opção B**: Adicione ao PATH do Windows
5. **Opção C**: Coloque na pasta do Python

## 🚀 Instalação Automática

Execute o script de instalação:

```cmd
install-python-deps-windows.bat
```

## 🔧 Instalação Manual

Se o script automático não funcionar:

```cmd
# 1. Verificar Python
python --version

# 2. Instalar dependências
python -m pip install selenium==4.15.0 pandas==2.1.3 openpyxl==3.1.2

# 3. Testar
python -c "import selenium, pandas, openpyxl; print('OK!')"
```

## 🎯 Executar Aplicação

```cmd
# Instalar dependências Node.js
npm install

# Executar aplicação
npm run dev
```

## ❌ Soluções para Problemas Comuns

### "python não é reconhecido"
- Reinstale Python marcando **"Add Python to PATH"**
- Ou adicione manualmente ao PATH: `C:\Users\SEU_USUARIO\AppData\Local\Programs\Python\Python3X\`

### "geckodriver not found"
```cmd
# Teste se geckodriver está funcionando:
geckodriver --version

# Se não funcionar, baixe e coloque em:
# C:\Windows\System32\geckodriver.exe
```

### "selenium module not found"
```cmd
python -m pip install --upgrade selenium pandas openpyxl
```

### Erro de permissão no scraping
- Execute o PowerShell como Administrador
- Ou desative temporariamente o antivírus

## 📋 Verificação Completa

Execute este comando para testar tudo:

```cmd
python -c "
import selenium
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
import pandas
import openpyxl
print('✅ Todas as dependências OK!')

# Testar Firefox headless
options = Options()
options.headless = True
driver = webdriver.Firefox(options=options)
driver.quit()
print('✅ Firefox + GeckoDriver OK!')
"
```

Se este comando executar sem erros, o scraping funcionará! 🎉

## 🔍 Testando o Scraping

1. Execute `npm run dev`
2. Acesse `http://localhost:8080`
3. Configure filtros (marca: Honda, carroceria: Sedan)
4. Clique em **"Executar Scraping"**
5. Aguarde 1-3 minutos para os resultados

## 📞 Suporte

Se ainda tiver problemas:
1. Execute `python --version` e `geckodriver --version`
2. Execute `npm run dev` e veja os logs do console
3. Verifique se o Firefox está instalado
4. Tente executar como Administrador
