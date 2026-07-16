# Configuração do Scraping de Carros

Este projeto inclui funcionalidade de scraping automático de carros usando Python e Selenium.

## Pré-requisitos

### 1. Python 3.8+
Instale Python 3.8 ou superior:
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip

# macOS (com Homebrew)
brew install python

# Windows
# Baixe de https://python.org
```

### 2. Firefox e GeckoDriver
O scraping usa Firefox headless:

```bash
# Ubuntu/Debian
sudo apt install firefox
wget https://github.com/mozilla/geckodriver/releases/download/v0.33.0/geckodriver-v0.33.0-linux64.tar.gz
tar -xzf geckodriver-v0.33.0-linux64.tar.gz
sudo mv geckodriver /usr/local/bin/
sudo chmod +x /usr/local/bin/geckodriver

# macOS (com Homebrew)
brew install firefox
brew install geckodriver

# Windows
# 1. Instale Firefox
# 2. Baixe geckodriver de https://github.com/mozilla/geckodriver/releases
# 3. Adicione ao PATH
```

### 3. Dependências Python
```bash
pip3 install -r requirements.txt
```

## Como Funciona

1. **Frontend**: Clique em "Buscar Carros" na interface web
2. **Backend**: Express chama o script Python com os filtros
3. **Scraping**: Python executa scraping em OLX e Webmotors
4. **Resultado**: Dados são retornados e exibidos na interface

## Sites Suportados

- **OLX**: Carros usados e seminovos
- **Webmotors**: Carros novos e usados

## Limitações

- Máximo 3 páginas por site (para performance)
- Timeout de 5 minutos por execução
- Firefox obrigatório (não funciona com Chrome nesta versão)

## Troubleshooting

### Erro "geckodriver not found"
```bash
# Verifique se geckodriver está no PATH
geckodriver --version

# Se não estiver, reinstale conforme instruções acima
```

### Erro "selenium module not found"
```bash
pip3 install selenium pandas openpyxl
```

### Timeout no scraping
- Sites podem estar lentos
- Conexão de internet lenta
- Muitos resultados encontrados

### Performance
O scraping é limitado propositalmente para não sobrecarregar os sites:
- 3 páginas máximo por site
- 20 carros máximo por site
- Delays entre requisições

## Desenvolvimento

Para modificar o scraping, edite `server/scraper/car_scraper.py`:

```python
# Adicionar novos sites
def scraping_novo_site(filtros):
    # Sua implementação aqui
    pass

# Modificar filtros
def executar_scraping(filtros_json):
    # Adicione sua lógica aqui
    pass
```
