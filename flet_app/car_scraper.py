import json
import sys
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import re
import unicodedata
from urllib.parse import quote
import os


def slugify(s: str) -> str:
    if not s:
        return ''
    s = str(s).strip().lower()
    # remove accents
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    # remove invalid chars
    s = re.sub(r'[^a-z0-9\s-]', '', s)
    # spaces to hyphens
    s = re.sub(r'\s+', '-', s)
    s = re.sub(r'-+', '-', s)
    return s


def normalize_text(s: str) -> str:
    if not s:
        return ''
    s = str(s).strip().lower()
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    return s

BODY_TYPE_CODES = {
    normalize_text('Hatch'): '479344',
    normalize_text('Sedã'): '452758',
    normalize_text('Sedan'): '452758',
    normalize_text('SUV'): '452759',
    normalize_text('Pick-Up'): '452756',
    normalize_text('Pickup'): '452756',
    normalize_text('Pick Up'): '452756',
    normalize_text('Minivan'): '452753',
    normalize_text('Monovolume'): '452752',
    normalize_text('Furgão'): '452750',
    normalize_text('Furgao'): '452750',
    normalize_text('Van'): '452755',
    normalize_text('Off-Road'): '452754',
    normalize_text('Off Road'): '452754',
}


def format_int_br(value: int) -> str:
    return f"{value:,}".replace(',', '.')


# Variáveis globais
parar_scraping = False
dados_carros = []
SEMINOVOS_VERBOSE = False
# Reference to currently active Selenium driver (if any) so external stop signal can attempt to close it
current_driver = None
STOP_SIGNAL_PATH = os.path.join(os.getcwd(), "STOP_SIGNAL.txt")

def should_stop():
    global parar_scraping, current_driver
    # External file-based stop signal (written by Node server)
    try:
        if os.path.exists(STOP_SIGNAL_PATH):
            logar("[STOP SIGNAL] Detected stop signal file.")
            parar_scraping = True
            try:
                os.remove(STOP_SIGNAL_PATH)
            except Exception:
                pass
    except Exception:
        pass

    if parar_scraping:
        # Attempt to quit any active Selenium driver immediately
        try:
            if current_driver:
                try:
                    logar("[STOP SIGNAL] Attempting to quit Selenium driver immediately.")
                    current_driver.quit()
                except Exception as e:
                    logar(f"[STOP SIGNAL] Error quitting driver: {e}")
                try:
                    current_driver = None
                except Exception:
                    pass
        except Exception:
            pass

    return parar_scraping

def log_seminovos(msg):
    try:
        if SEMINOVOS_VERBOSE:
            logar(f"[SEMINOVOS-DBG] {msg}")
    except Exception:
        pass


def criar_driver_headless():
    options = Options()
    options.headless = True  # Modo invisível

    # Adicionar argumentos para melhor compatibilidade
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')

    # Configurações específicas para Windows
    options.set_preference("dom.webdriver.enabled", False)
    options.set_preference('useAutomationExtension', False)

    try:
        service = Service()  # Deixa o Selenium encontrar o geckodriver automaticamente
        global current_driver
        driver = webdriver.Firefox(service=service, options=options)
        try:
            current_driver = driver
        except Exception:
            pass
        return driver
    except Exception as e:
        logar(f"❌ Erro ao criar driver Firefox: {e}")
        logar("💡 Verifique se Firefox e GeckoDriver estão instalados")
        raise

def logar(mensagem):
    # Remover emojis para compatibilidade Windows CP1252
    mensagem_limpa = mensagem.encode('ascii', 'ignore').decode('ascii')
    timestamp = time.strftime('%H:%M:%S')
    print(f"[{timestamp}] [SCRAPER] {mensagem_limpa}")

def add_dado(dado):
    # Normalize commonly used fields to improve downstream exports and ranking
    try:
        # Portas: prefer numeric
        portas = None
        for k in ("Portas", "portas"):
            if k in dado and dado[k] is not None and str(dado[k]).strip() != "":
                m = re.search(r"(\d+)", str(dado[k]))
                portas = m.group(1) if m else str(dado[k]).strip()
                break
        if portas:
            dado["Portas"] = portas
            dado["portas"] = portas

        # Quilometragem: normalize to e.g. '34200 km' or keep original
        km_val = None
        for k in ("Quilometragem", "quilometragem", "KM", "km"):
            if k in dado and dado[k]:
                s = str(dado[k])
                m = re.search(r"([\d\.]+)\s*km", s, flags=re.I)
                if m:
                    km_val = m.group(0)
                else:
                    # extract numbers
                    m2 = re.search(r"([\d\.]+)", s)
                    if m2:
                        km_val = m2.group(1) + " km"
                    else:
                        km_val = s.strip()
                break
        if km_val:
            dado["Quilometragem"] = km_val
            dado["quilometragem"] = km_val
            dado["KM"] = km_val
            dado["km"] = km_val

        # Potência do Motor: prefer explicit hp/cv values; if only displacement (e.g., '1.0') keep as potenciaMotor but also set 'motor'
        potencia = None
        for k in ("Potência do Motor", "potenciaMotor", "potencia", "Potencia"):
            if k in dado and dado[k]:
                potencia = str(dado[k]).strip()
                break
        if potencia:
            # if contains hp or cv keep as-is
            if re.search(r"\b(hp|cv)\b", potencia, flags=re.I):
                dado["Potência do Motor"] = potencia
                dado["potenciaMotor"] = potencia
                dado["Potencia"] = potencia
            else:
                # may be '1.0' displacement — set both potenciaMotor and motor fields
                dado["potenciaMotor"] = potencia
                dado["Potência do Motor"] = potencia
                dado["motor"] = potencia
                dado["Motor"] = potencia

        # Direção / Tipo de Direção normalization
        direc = None
        for k in ("Direção", "direcao", "tipoDirecao", "tipo de direcao", "Tipo de Direção"):
            if k in dado and dado[k]:
                direc = str(dado[k]).strip()
                break
        if direc:
            dado["Direção"] = direc
            dado["direcao"] = direc
            dado["tipoDirecao"] = direc

        # Câmbio normalization (Manual / Automático)
        camb = None
        for k in ("Câmbio", "cambio", "Transmissão", "transmissao"):
            if k in dado and dado[k]:
                camb = str(dado[k]).strip()
                break
        if camb:
            dado["Câmbio"] = camb
            dado["cambio"] = camb

    except Exception as e:
        # best-effort normalization — do not block adding the record
        logar(f"[WARN] Erro ao normalizar dado: {e}")

    dados_carros.append(dado)
    try:
        portal = dado.get('Portal', 'Portal')
        nome = dado.get('Nome do Carro', 'Carro')
        logar(f"[OK] {portal} - {nome}")
        print("EVENT_JSON:" + json.dumps(dado, ensure_ascii=False))
        sys.stdout.flush()
    except Exception:
        pass


def add_dado_improved(dado):
    # Normalize commonly used fields to improve downstream exports and ranking
    try:
        # PORTAS: prefer numeric only; ignore boolean answers like 'Sim'/'Não'
        portas_val = None
        for k in ("Portas", "portas"):
            if k in dado and dado[k] is not None and str(dado[k]).strip() != "":
                s = str(dado[k]).strip()
                m = re.search(r"(\d+)", s)
                if m:
                    portas_val = m.group(1)
                break
        if portas_val:
            dado["Portas"] = portas_val
            dado["portas"] = portas_val

        # QUILOMETRAGEM: normalize to '<number> km'
        km_val = None
        for k in ("Quilometragem", "quilometragem", "KM", "km"):
            if k in dado and dado[k]:
                s = str(dado[k])
                m = re.search(r"([\d\.]+)\s*km", s, flags=re.I)
                if m:
                    km_val = m.group(1).replace('.', '') + " km"
                else:
                    m2 = re.search(r"([\d\.]+)", s)
                    if m2:
                        km_val = m2.group(1).replace('.', '') + " km"
                    else:
                        km_val = s.strip()
                break
        if km_val:
            dado["Quilometragem"] = km_val
            dado["quilometragem"] = km_val
            dado["KM"] = km_val
            dado["km"] = km_val

        # POTÊNCIA / MOTOR: handle horsepower (hp/cv) and displacement (e.g., '1.3') consistently
        potencia = None
        for k in ("Potência do Motor", "potenciaMotor", "potencia", "Potencia"):
            if k in dado and dado[k]:
                potencia = str(dado[k]).strip()
                break
        # if not present, try the Motor field
        if not potencia:
            for k in ("Motor", "motor"):
                if k in dado and dado[k]:
                    potencia = str(dado[k]).strip()
                    break

        if potencia:
            # horsepower explicit
            if re.search(r"\b(hp|cv)\b", potencia, flags=re.I):
                dado["Potência do Motor"] = potencia
                dado["potenciaMotor"] = potencia
                dado["Potencia"] = potencia
            else:
                # numeric-like value -> treat as displacement (motor)
                m_disp = re.search(r"(\d+[\.,]?\d*)", potencia)
                if m_disp:
                    disp = m_disp.group(1).replace(',', '.')
                    dado["motor"] = disp
                    dado["Motor"] = disp
                    # also store in potencia fields for compatibility
                    dado["potenciaMotor"] = disp
                    dado["Potência do Motor"] = disp
                    dado["Potencia"] = disp
                else:
                    # fallback: store raw
                    dado["Potência do Motor"] = potencia
                    dado["potenciaMotor"] = potencia
                    dado["Potencia"] = potencia

        # DIREÇÃO / TIPO DE DIREÇÃO normalization
        direc = None
        for k in ("Direção", "direcao", "tipoDirecao", "tipo de direcao", "Tipo de Direção"):
            if k in dado and dado[k]:
                direc = str(dado[k]).strip()
                break
        if direc:
            dado["Direção"] = direc
            dado["direcao"] = direc
            dado["tipoDirecao"] = direc

        # CÂMBIO normalization (Manual / Automático)
        camb = None
        for k in ("Câmbio", "cambio", "Transmissão", "transmissao"):
            if k in dado and dado[k]:
                camb = str(dado[k]).strip()
                break
        if camb:
            dado["Câmbio"] = camb
            dado["cambio"] = camb

    except Exception as e:
        logar(f"[WARN] Erro ao normalizar dado: {e}")

    # append to global list and emit event like original add_dado
    dados_carros.append(dado)
    try:
        portal = dado.get('Portal', 'Portal')
        nome = dado.get('Nome do Carro', 'Carro')
        logar(f"[OK] {portal} - {nome}")
        print("EVENT_JSON:" + json.dumps(dado, ensure_ascii=False))
        sys.stdout.flush()
    except Exception:
        pass

# keep the old add_dado name but point to improved function so other code continues to call add_dado
add_dado = add_dado_improved

def fetch_via_zenrows(page_url: str, api_key: str, waits=(3000,6000,9000,12000)) -> str:
    """Fetch page via ZenRows and return HTML text. Returns empty string on failure."""
    try:
        from urllib.request import urlopen
    except Exception:
        return ''
    for w in waits:
        try:
            zen_url = (
                "https://api.zenrows.com/v1/?" +
                f"url={quote(page_url, safe='')}&apikey={quote(api_key)}&js_render=true&premium_proxy=true&antibot=true&wait={w}"
            )
            with urlopen(zen_url, timeout=90) as resp:
                html_text = resp.read().decode('utf-8', errors='ignore')
            # quick sanity probe
            if html_text and len(html_text) > 100:
                return html_text
        except Exception as e:
            logar(f"[ZenRows] fetch failed for {page_url} wait={w}: {e}")
            continue
    return ''

def extract_olx_details_from_html(html_text: str, forbidden_words: list) -> dict:
    details = {
        "ano": "",
        "potenciaMotor": "",
        "portas": "",
        "direcao": "",
        "cambio": "",
        "tipoDirecao": "",
        "combustivel": "",
        "quilometragem": "",
        "descricao": "",
        "palavrasProibidas": []
    }
    try:
        body = html_text or ''
        # Year
        m = re.search(r"\b(19|20)\d{2}\b", body)
        if m:
            details['ano'] = m.group(0)
        # Quilometragem
        m = re.search(r"([\d\.]+)\s*km", body, flags=re.I)
        if m:
            details['quilometragem'] = m.group(1).replace('.', '') + ' km'
        # Potencia (hp/cv)
        m = re.search(r"pot[eê]ncia[:\s\n]*([\d\.,]+\s*(hp|cv)?)", body, flags=re.I)
        if m:
            details['potenciaMotor'] = m.group(1).strip()
        # Portas
        m = re.search(r"\bportas?\b[:\s\n]*([\d]+)", body, flags=re.I)
        if m:
            details['portas'] = m.group(1)
        # Direcao / Tipo de direcao
        m = re.search(r"\b(direc(?:ç|c)ao|direção|tipo de direção|tipo de direcao)[:\s\n]*([A-Za-zÀ-ú0-9 ]{2,30})", body, flags=re.I)
        if m:
            details['direcao'] = m.group(2).strip()
            details['tipoDirecao'] = m.group(2).strip()
        # Cambio
        m = re.search(r"\b(c[âa]mbi[oõ]s?|transmiss(?:ã|a)o)[:\s\n]*([A-Za-z0-9\s-]{3,30})", body, flags=re.I)
        if m:
            details['cambio'] = m.group(2).strip()
        # Combustivel
        m = re.search(r"\bcombust[ií]vel[:\s\n]*([A-Za-z0-9\s/]{3,30})", body, flags=re.I)
        if m:
            details['combustivel'] = m.group(1).strip()
        # Description: meta description or og:description
        m = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']', html_text, flags=re.I)
        if not m:
            m = re.search(r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\']([^"\']+)["\']', html_text, flags=re.I)
        if m:
            desc = re.sub(r"\s+", " ", m.group(1)).strip()
            details['descricao'] = desc
        else:
            # fallback: take first large paragraph
            m = re.search(r'<p[^>]{0,120}>([^<]{50,400})</p>', html_text, flags=re.I)
            if m:
                details['descricao'] = re.sub(r"\s+", " ", m.group(1)).strip()
        # forbidden words
        desc_norm = normalize_text(details.get('descricao',''))
        for w in forbidden_words or []:
            if normalize_text(w.strip()) and normalize_text(w.strip()) in desc_norm:
                details['palavrasProibidas'].append(w.strip())
    except Exception as e:
        logar(f"[OLX][HTML] erro ao extrair detalhes do html: {e}")
    return details


def extract_details_seminovos_from_html(html_text: str, forbidden_words: list) -> dict:
    details = {
        "quilometragem": "",
        "cambio": "",
        "ano": "",
        "portas": "",
        "combustivel": "",
        "cor": "",
        "descricao": "",
        "motor": "",
        "potenciaMotor": "",
        "palavrasProibidas": []
    }
    try:
        body = html_text or ''
        # attempt structured block extraction: look for campo/valor pairs
        pairs = re.findall(r'<(?:div|li|span)[^>]+class=["\'][^"\']*(campo|label)[^"\']*["\'][^>]*>([^<]+)</(?:div|li|span)>\s*<(?:div|span)[^>]+class=["\'][^"\']*(valor|value)[^"\']*["\'][^>]*>([^<]+)</(?:div|span)>', body, flags=re.I)
        if pairs:
            for p in pairs:
                key = normalize_text(p[1])
                val = p[3].strip()
                if 'quilometr' in key:
                    m = re.search(r'([\d\.]+)\s*km', val, flags=re.I)
                    details['quilometragem'] = (m.group(1).replace('.','') + ' km') if m else val
                elif 'cambi' in key or 'transmiss' in key:
                    details['cambio'] = val
                elif 'ano' in key:
                    details['ano'] = val
                elif 'porta' in key:
                    m = re.search(r'(\d+)', val)
                    if m: details['portas'] = m.group(1)
                elif 'combust' in key:
                    details['combustivel'] = val
                elif 'cor' in key:
                    details['cor'] = val
        # fallback regex extractions
        if not details['quilometragem']:
            m = re.search(r'([\d\.]+)\s*km', body, flags=re.I)
            if m:
                details['quilometragem'] = m.group(1).replace('.', '') + ' km'
        if not details['ano']:
            m = re.search(r"\b(19|20)\d{2}\b", body)
            if m:
                details['ano'] = m.group(0)
        if not details['portas']:
            m = re.search(r"\bportas?\b[:\s\n]*([\d]+)", body, flags=re.I)
            if m:
                details['portas'] = m.group(1)
        if not details['cambio']:
            m = re.search(r"\b(c[âa]mbi[oõ]|transmiss)[:\s\n]*([A-Za-z0-9\s-]{3,30})", body, flags=re.I)
            if m:
                details['cambio'] = m.group(2).strip()
        # description
        m = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']', html_text, flags=re.I)
        if not m:
            m = re.search(r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\']([^"\']+)["\']', html_text, flags=re.I)
        if m:
            details['descricao'] = re.sub(r"\s+", " ", m.group(1)).strip()
        else:
            m = re.search(r'<p[^>]{0,120}>([^<]{50,400})</p>', html_text, flags=re.I)
            if m:
                details['descricao'] = re.sub(r"\s+", " ", m.group(1)).strip()
        # forbidden words
        desc_norm = normalize_text(details.get('descricao',''))
        for w in forbidden_words or []:
            if normalize_text(w.strip()) and normalize_text(w.strip()) in desc_norm:
                details['palavrasProibidas'].append(w.strip())
    except Exception as e:
        log_seminovos(f"[SEMINOVOS][HTML] erro ao extrair detalhes: {e}")
    return details

def scraping_olx(filtros):
    try:
        # If ZenRows key provided, use it to fetch listing and detail pages (avoid Selenium)
        api_key = (filtros.get('zenrows_api_key') or '').strip() or os.getenv('ZENROWS_API_KEY') or ''
        if api_key:
            logar("[OLX][ZenRows] Usando ZenRows para buscar listagens e detalhes")
            forbidden_words = filtros.get("forbiddenWords", []) or []
            # Build base URL similar to Selenium path
            cidade = (filtros.get("cidade") or "belo-horizonte").strip().lower().replace(" ", "-")
            cidade = ''.join(ch for ch in cidade if ch.isalnum() or ch == '-')
            sub_cidade = f"/grande-belo-horizonte/{cidade}" if cidade and cidade != "belo-horizonte" else ""
            base = f"https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios/estado-mg/belo-horizonte-e-regiao{sub_cidade}"
            driver.get(base)
            time.sleep(3)


            modelo_slug = slugify(filtros.get("modelo") or '')
            carroceria_slug = slugify(filtros.get("carroceria") or '')
            if not filtros.get("marca") and carroceria_slug:
                base = f"https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios/{carroceria_slug}/estado-mg/belo-horizonte-e-regiao{sub_cidade}"
            elif filtros.get("marca"):
                marca_slug = slugify(filtros.get("marca"))
                if modelo_slug and carroceria_slug:
                    base = f"https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios/{marca_slug}/{modelo_slug}/{carroceria_slug}/estado-mg/belo-horizonte-e-regiao{sub_cidade}"
                elif modelo_slug:
                    base = f"https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios/{marca_slug}/{modelo_slug}/estado-mg/belo-horizonte-e-regiao{sub_cidade}"
                elif carroceria_slug:
                    base = f"https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios/{marca_slug}/{carroceria_slug}/estado-mg/belo-horizonte-e-regiao{sub_cidade}"
                else:
                    base = f"https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios/{marca_slug}/estado-mg/belo-horizonte-e-regiao{sub_cidade}"

            filtros_url = []
            if filtros.get("precoMin") or filtros.get("preco_min"):
                filtros_url.append(f"ps={filtros.get('precoMin', filtros.get('preco_min'))}")
            if filtros.get("precoMax") or filtros.get("preco_max"):
                filtros_url.append(f"pe={filtros.get('precoMax', filtros.get('preco_max'))}")
            if filtros.get("anoMin") or filtros.get("ano_min"):
                filtros_url.append(f"rs={filtros.get('anoMin', filtros.get('ano_min'))}")
            if filtros.get("anoMax") or filtros.get("ano_max"):
                filtros_url.append(f"re={filtros.get('anoMax', filtros.get('ano_max'))}")
            if filtros.get('kmMin') or filtros.get('km_min'):
                filtros_url.append(f"mi={filtros.get('kmMin', filtros.get('km_min'))}")
            if filtros.get('kmMax') or filtros.get('km_max'):
                filtros_url.append(f"me={filtros.get('kmMax', filtros.get('km_max'))}")

            url = base
            if filtros_url:
                url += "?" + "&".join(filtros_url)

            collected_links = []
            for page in range(1, 6):
                page_url = url + ("&" if "?" in url else "?") + f"page={page}"
                html_text = fetch_via_zenrows(page_url, api_key)
                if not html_text:
                    continue
                # try to find OLX ad links
                matches = re.findall(r'href=["\'](https?://www\\.olx\\.com\\.br/[^"']+)["\']', html_text, flags=re.I)
                for m in matches:
                    if m and m not in collected_links and '/autos-e-pecas/' in m:
                        collected_links.append(m.split('?')[0])
                if len(collected_links) >= 200:
                    break

            forbidden = filtros.get('forbiddenWords') or []
            for link in collected_links:
                if should_stop():
                    break
                try:
                    d_html = fetch_via_zenrows(link, api_key)
                    if not d_html:
                        continue
                    details = extract_olx_details_from_html(d_html, forbidden)
                    nome = ''
                    mn = re.search(r'<h1[^>]*>([^<]+)</h1>', d_html, flags=re.I)
                    if mn:
                        nome = mn.group(1).strip()
                    preco = ''
                    mp = re.search(r'(?:R\$|R\s?\$)\s*[\d\.,]+', d_html)
                    if mp:
                        preco = mp.group(0)
                    imagem = ''
                    mg = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']', d_html, flags=re.I)
                    if mg:
                        imagem = mg.group(1)
                    car_data = {
                        'Nome do Carro': nome or 'OLX Car',
                        'Valor': preco,
                        'KM': details.get('quilometragem',''),
                        'Localização': '',
                        'Imagem': imagem,
                        'Link': link,
                        'Portal': 'OLX'
                    }
                    car_data.update({
                        "Ano": details.get("ano", ''),
                        "Motor": details.get("motor", ''),
                        "Potência do Motor": details.get("potenciaMotor", ''),
                        "Portas": details.get("portas", ''),
                        "Direção": details.get("direcao", ''),
                        "Câmbio": details.get("cambio", ''),
                        "Tipo de Direção": details.get("tipoDirecao", ''),
                        "Combustível": details.get("combustivel", ''),
                        "Quilometragem": details.get("quilometragem", ''),
                        "Descrição": details.get("descricao", ''),
                        "Palavras Proibidas": details.get("palavrasProibidas", [])
                    })
                    add_dado(car_data)
                except Exception as e:
                    logar(f"[OLX][ZenRows] Erro processando link {link}: {e}")
            return

        options = Options()
        options.headless = True
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        global current_driver
        driver = webdriver.Firefox(service=Service(), options=options)
        try:
            current_driver = driver
        except Exception:
            pass

        forbidden_words = filtros.get("forbiddenWords", []) or []
        capture_details = filtros.get("capture_details", True)

        # Gerar URL da OLX baseada nos filtros
        cidade = (filtros.get("cidade") or "belo-horizonte").strip().lower().replace(" ", "-")
        # limpar caracteres especiais para slug
        cidade = ''.join(ch for ch in cidade if ch.isalnum() or ch == '-')
        sub_cidade = f"/grande-belo-horizonte/{cidade}" if cidade and cidade != "belo-horizonte" else ""

        base = f"https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios/estado-mg/belo-horizonte-e-regiao{sub_cidade}"
        filtros_url = []

        modelo_slug = slugify(filtros.get("modelo") or '')
        carroceria_slug = slugify(filtros.get("carroceria") or '')

        # If no brand provided but carroceria is, use /carroceria/ path
        if not filtros.get("marca") and carroceria_slug:
            base = f"https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios/{carroceria_slug}/estado-mg/belo-horizonte-e-regiao{sub_cidade}"

        # Aplicar filtros adicionais que não são passados via URL na OLX
        try:
            # Filtro de portas
            if filtros.get("portas"):
                portas_valor = filtros.get("portas", "").strip()
                if portas_valor:
                    try:
                        # Procura por fieldset com legend contendo "Portas"
                        fieldsets = driver.find_elements(By.CSS_SELECTOR, 'fieldset')
                        for fieldset in fieldsets:
                            try:
                                legend = fieldset.find_element(By.TAG_NAME, 'legend')
                                if 'portas' in legend.text.lower() or 'doors' in legend.text.lower():
                                    checkboxes = fieldset.find_elements(By.CSS_SELECTOR, 'input[type="checkbox"]')
                                    for checkbox in checkboxes:
                                        try:
                                            parent = checkbox.find_element(By.XPATH, "ancestor::label")
                                            label_text = parent.text.lower()
                                            if portas_valor.lower() in label_text:
                                                if not checkbox.is_selected():
                                                    driver.execute_script("arguments[0].click();", checkbox)
                                                    time.sleep(0.5)
                                                logar(f"[OLX] Filtro Portas aplicado: {portas_valor}")
                                                break
                                        except Exception:
                                            continue
                                    break
                            except Exception:
                                continue
                    except Exception as e:
                        logar(f"[OLX] Aviso: Nao foi possivel aplicar filtro de portas: {e}")

            # Filtro de combustível
            if filtros.get("combustivel"):
                combustivel_valor = filtros.get("combustivel", "").strip().lower()
                try:
                    fieldsets = driver.find_elements(By.CSS_SELECTOR, 'fieldset')
                    for fieldset in fieldsets:
                        try:
                            legend = fieldset.find_element(By.TAG_NAME, 'legend')
                            if 'combustível' in legend.text.lower() or 'combustivel' in legend.text.lower():
                                checkboxes = fieldset.find_elements(By.CSS_SELECTOR, 'input[type="checkbox"]')
                                for checkbox in checkboxes:
                                    try:
                                        parent = checkbox.find_element(By.XPATH, "ancestor::label")
                                        label_text = parent.text.lower()
                                        if combustivel_valor in label_text:
                                            if not checkbox.is_selected():
                                                driver.execute_script("arguments[0].click();", checkbox)
                                                time.sleep(0.5)
                                            logar(f"[OLX] Filtro Combustível aplicado: {combustivel_valor}")
                                            break
                                    except Exception:
                                        continue
                                break
                        except Exception:
                            continue
                except Exception as e:
                    logar(f"[OLX] Aviso: Nao foi possivel aplicar filtro de combustível: {e}")

            # Filtro de transmissão
            if filtros.get("transmissao"):
                transmissao_valor = filtros.get("transmissao", "").strip().lower()
                try:
                    fieldsets = driver.find_elements(By.CSS_SELECTOR, 'fieldset')
                    for fieldset in fieldsets:
                        try:
                            legend = fieldset.find_element(By.TAG_NAME, 'legend')
                            if 'transmissão' in legend.text.lower() or 'transmissao' in legend.text.lower():
                                checkboxes = fieldset.find_elements(By.CSS_SELECTOR, 'input[type="checkbox"]')
                                for checkbox in checkboxes:
                                    try:
                                        parent = checkbox.find_element(By.XPATH, "ancestor::label")
                                        label_text = parent.text.lower()
                                        if transmissao_valor in label_text:
                                            if not checkbox.is_selected():
                                                driver.execute_script("arguments[0].click();", checkbox)
                                                time.sleep(0.5)
                                            logar(f"[OLX] Filtro Transmissão aplicado: {transmissao_valor}")
                                            break
                                    except Exception:
                                        continue
                                break
                        except Exception:
                            continue
                except Exception as e:
                    logar(f"[OLX] Aviso: Nao foi possivel aplicar filtro de transmissão: {e}")

            # Filtro de cor
            if filtros.get("cor"):
                cor_valor = filtros.get("cor", "").strip().lower()
                try:
                    fieldsets = driver.find_elements(By.CSS_SELECTOR, 'fieldset')
                    for fieldset in fieldsets:
                        try:
                            legend = fieldset.find_element(By.TAG_NAME, 'legend')
                            if 'cor' in legend.text.lower() or 'color' in legend.text.lower():
                                checkboxes = fieldset.find_elements(By.CSS_SELECTOR, 'input[type="checkbox"]')
                                for checkbox in checkboxes:
                                    try:
                                        parent = checkbox.find_element(By.XPATH, "ancestor::label")
                                        label_text = parent.text.lower()
                                        if cor_valor in label_text:
                                            if not checkbox.is_selected():
                                                driver.execute_script("arguments[0].click();", checkbox)
                                                time.sleep(0.5)
                                            logar(f"[OLX] Filtro Cor aplicado: {cor_valor}")
                                            break
                                    except Exception:
                                        continue
                                break
                        except Exception:
                            continue
                except Exception as e:
                    logar(f"[OLX] Aviso: Nao foi possivel aplicar filtro de cor: {e}")

            time.sleep(1)
        except Exception as e:
            logar(f"[OLX] Aviso: Erro ao aplicar filtros dinamicos: {e}")

        pagina = 1
        while not should_stop() and pagina <= 5:  # Limitar a 5 páginas para não demorar muito
            logar(f"[OLX] Pagina {pagina}")
            try:
                # wait for any ad-like element to appear
                WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.CSS_SELECTOR, 'section.olx-adcard, li[data-lurker-listitemid], a[data-testid="ad-card"], .sc-1fcmfeb-2')))
            except:
                logar("[OLX] Nenhum anuncio encontrado ou pagina nao carregou (fallback check). Tentando seletores alternativos.")

            # Try multiple possible selectors to find ads (fallbacks for markup changes)
            anuncios = []
            try:
                anuncios = driver.find_elements(By.CSS_SELECTOR, 'section.olx-adcard')
            except:
                anuncios = []

            if not anuncios:
                try:
                    anuncios = driver.find_elements(By.CSS_SELECTOR, 'li[data-lurker-listitemid], a[data-testid="ad-card"], .sc-1fcmfeb-2, div.sc-1fcmfeb-2')
                except:
                    anuncios = []

            # Final fallback: any anchor inside main list that looks like an ad
            if not anuncios:
                try:
                    anchors = driver.find_elements(By.CSS_SELECTOR, 'a[href^="https://www.olx.com.br/ans/"], a[href*="/anuncio/"]')
                    anuncios = anchors[:30]
                except:
                    anuncios = []

            # Filter out recommendation/carousel items (e.g., 'Baseado na sua navegação' or Rec-Gallery carousels)
            def is_recommendation(el):
                try:
                    # ancestor with explicit Rec-Gallery data-component
                    el.find_element(By.XPATH, "ancestor::*[@data-component='Rec-Gallery']")
                    return True
                except Exception:
                    pass
                try:
                    # ancestor containing a 'Baseado na sua navegação' header
                    el.find_element(By.XPATH, "ancestor::*[descendant::h2[contains(normalize-space(.),'Baseado na sua navegação')]]")
                    return True
                except Exception:
                    pass
                try:
                    # ancestor with classes that usually indicate recommendation/gallery blocks
                    el.find_element(By.XPATH, "ancestor::*[contains(@class,'RecommendationGallery') or contains(@class,'Recommendation')]")
                    return True
                except Exception:
                    pass
                return False

            filtered = []
            for a in anuncios:
                try:
                    if is_recommendation(a):
                        continue
                except Exception:
                    pass
                filtered.append(a)
            anuncios = filtered

            if not anuncios:
                logar("[OLX] Nenhum anuncio detectado com seletores conhecidos. Salvando snapshot para analise.")
                try:
                    with open('olx_page_snapshot.html', 'w', encoding='utf-8') as f:
                        f.write(driver.page_source[:100000])
                except:
                    pass
                break

            # Store the current listing page URL before processing individual cars
            listing_page_url = driver.current_url

            # First pass: collect car data from list view
            cars_to_process = []
            for anuncio in anuncios:
                if should_stop():
                    break
                try:
                    # Attempt to extract name/value/image from ad container or anchor
                    nome = ""
                    try:
                        nome = anuncio.find_element(By.CSS_SELECTOR, 'h2').text.strip()
                    except:
                        try:
                            nome = anuncio.text.split('\n')[0].strip()
                        except:
                            nome = ''
                    imagem = ''
                    try:
                        img_el = anuncio.find_element(By.CSS_SELECTOR, 'picture img')
                        imagem = img_el.get_attribute('src')
                    except:
                        try:
                            img_el = anuncio.find_element(By.CSS_SELECTOR, 'img')
                            imagem = img_el.get_attribute('src')
                        except:
                            imagem = ''
                    valor = ''
                    price_selectors = [
                        'span[data-testid="ad-price"]',
                        'div[data-testid="ad-price"]',
                        'span[data-testid="listing-card-price"]',
                        '.olx-adcard__price',
                        '.sc-1fcmfeb-4',
                        '.ad-card__price',
                        '.price',
                    ]
                    for selector in price_selectors:
                        try:
                            price_el = anuncio.find_element(By.CSS_SELECTOR, selector)
                            text = price_el.text.strip()
                            if text:
                                valor = text
                                break
                        except Exception:
                            continue
                    if not valor:
                        try:
                            raw_text = anuncio.text
                            if raw_text:
                                for line in [line.strip() for line in raw_text.splitlines() if line.strip()]:
                                    cleaned = line.replace('\u00a0', ' ')
                                    if 'R$' in cleaned:
                                        valor = cleaned
                                        break
                        except Exception:
                            valor = ''
                    km = ''
                    motor = ''
                    try:
                        detalhes = anuncio.find_elements(By.CSS_SELECTOR, '.olx-adcard__detail')
                        if detalhes:
                            km = detalhes[0].get_attribute('aria-label') or ''
                            # Try to extract motor from other detail elements
                            for detalhe in detalhes:
                                aria_label = detalhe.get_attribute('aria-label') or ''
                                if 'motor' in aria_label.lower():
                                    motor = aria_label.replace('Motor ', '').strip()
                                    break
                    except:
                        km = ''
                    local = ''
                    try:
                        local = anuncio.find_element(By.CSS_SELECTOR, '.olx-adcard__location').text.strip()
                    except:
                        local = ''
                    link = ''
                    try:
                        link = anuncio.get_attribute('href') or anuncio.find_element(By.CSS_SELECTOR, 'a').get_attribute('href')
                    except:
                        link = ''

                    # Aplicar filtros adicionais locais (modelo, km, carroceria) usando normalização
                    modelo = normalize_text(filtros.get('modelo') or '')
                    nome_norm = normalize_text(nome)
                    if modelo and modelo not in nome_norm:
                        continue
                    carroceria = normalize_text(filtros.get('carroceria') or '')
                    if carroceria and carroceria not in nome_norm:
                        continue
                    try:
                        km_numbers = ''.join(ch for ch in km if ch.isdigit())
                        if km_numbers:
                            vkm = int(km_numbers)
                            kmin = int(filtros.get('kmMin') or filtros.get('km_min') or 0)
                            kmax = int(filtros.get('kmMax') or filtros.get('km_max') or 0) or 10**9
                            if vkm < kmin or vkm > kmax:
                                continue
                    except Exception:
                        pass

                    car_data = {
                        "Nome do Carro": nome,
                        "Valor": valor,
                        "KM": km,
                        "Motor": motor,
                        "Localização": local,
                        "Imagem": imagem,
                        "Link": link,
                        "Portal": "OLX"
                    }

                    # Store car data with its link for detailed processing later
                    if link:
                        cars_to_process.append((car_data, link))
                    else:
                        add_dado(car_data)
                        logar(f"[OK] OLX - {nome}")

                except Exception:
                    continue

            # Second pass: extract detailed information for each car (avoiding stale element references)
            for car_data, link in cars_to_process:
                if should_stop():
                    break
                try:
                    if capture_details:
                        try:
                            details = extract_olx_details(driver, link, forbidden_words, listing_page_url)
                            car_data.update({
                                "Ano": details["ano"],
                                "Motor": details.get("motor", "") ,
                                "Potência do Motor": details["potenciaMotor"],
                                "Portas": details["portas"],
                                "Direção": details["direcao"],
                                "Câmbio": details["cambio"],
                                "Tipo de Direção": details["tipoDirecao"],
                                "Combustível": details["combustivel"],
                                "Quilometragem": details["quilometragem"],
                                "Descrição": details["descricao"],
                                "Palavras Proibidas": details["palavrasProibidas"]
                            })
                        except Exception as e:
                            logar(f"[OLX] Erro ao capturar detalhes: {e}")

                    add_dado(car_data)
                    logar(f"[OK] OLX - {car_data['Nome do Carro']}")
                except Exception as e:
                    logar(f"[OLX] Erro ao processar carro detalhado: {e}")
                    continue

            # Próxima página: try rel=next or aria-label/title fallbacks
            try:
                next_link = None
                advanced = False

                # Prefer anchors with rel="next"
                try:
                    el = driver.find_element(By.CSS_SELECTOR, 'a[rel="next"]')
                    href = el.get_attribute('href')
                    if href:
                        next_link = href
                        advanced = True
                except Exception:
                    pass

                # aria-label / title fallbacks
                if not advanced:
                    try:
                        el = driver.find_element(By.CSS_SELECTOR, 'a[aria-label*="Próxima"], a[title*="Próxima"], a[aria-label*="Avançar"], a[title*="Avançar"]')
                        href = el.get_attribute('href')
                        if href:
                            next_link = href
                            advanced = True
                    except Exception:
                        pass

                # Inspect anchors by text content
                if not advanced:
                    try:
                        anchors = driver.find_elements(By.TAG_NAME, 'a')
                        for anchor in anchors:
                            label = normalize_text(anchor.text or '')
                            if not label:
                                continue
                            if 'proxima' in label or 'proxima pagina' in label or 'avancar' in label or 'next' in label:
                                href = anchor.get_attribute('href')
                                if href:
                                    next_link = href
                                    advanced = True
                                    break
                    except Exception:
                        pass

                # Button element wrapping the next-page anchor
                if not advanced:
                    try:
                        button = driver.find_element(By.XPATH, "//button[contains(@class,'olx-core-button')][descendant::a]")
                        anchor = button.find_element(By.TAG_NAME, 'a')
                        label = normalize_text(anchor.text or '')
                        if label and ('proxima' in label or 'proxima pagina' in label or 'avancar' in label or 'next' in label):
                            href = anchor.get_attribute('href')
                            if href:
                                next_link = href
                                advanced = True
                    except Exception:
                        pass

                if advanced and next_link:
                    driver.get(next_link)
                    pagina += 1
                    time.sleep(2)
                else:
                    break
            except Exception:
                break

        driver.quit()

    except Exception as e:
        logar(f"[ERRO] OLX - Erro: {str(e)}")

# The file continues with the full implementations for other portals and the main executar_scraping function
# (identical to server/scraper/car_scraper.py).
