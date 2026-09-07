import pyautogui
import pytesseract
from PIL import Image
import re

# =========================================
# CONFIGURAÇÃO TESSERACT (WINDOWS)
# =========================================
# Se o Tesseract não estiver no PATH do Windows, defina o caminho executável abaixo:
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def obter_titulo_janela():
    """Tenta identificar o título da janela atualmente em foco."""
    try:
        import pygetwindow as gw
        janela = gw.getActiveWindow()
        if janela and janela.title.strip():
            return janela.title.strip()
    except Exception:
        pass
    return "Tela Ativa"

def ler_tela_resumida():
    """
    Captura a tela atual com PyAutoGUI, lê o texto via OCR e gera
    um resumo direto e acessível sem ler conteúdos poluídos.
    """
    titulo = obter_titulo_janela()

    # Captura de tela via PyAutoGUI
    screenshot = pyautogui.screenshot()

    try:
        # Extração de texto por OCR (tenta português primeiro)
        texto_bruto = pytesseract.image_to_string(screenshot, lang='por')
    except Exception:
        try:
            texto_bruto = pytesseract.image_to_string(screenshot)
        except Exception as e:
            return f"Você está em {titulo}, mas não foi possível processar a leitura visual no momento."

    # Tratamento e filtragem de linhas curtas ou ruídos visuais
    linhas = [
        linha.strip() 
        for linha in texto_bruto.split('\n') 
        if len(linha.strip()) > 4 and not linha.strip().isdigit()
    ]

    if not linhas:
        return f"Você está na janela {titulo}, mas não detectei textos relevantes para leitura."

    # Seleciona as primeiras linhas mais relevantes para montar o contexto
    destaques = linhas[:3]
    contexto = " ".join(destaques)

    # Limpa excesso de espaços
    contexto = re.sub(r'\s+', ' ', contexto)

    return f"Você está em {titulo}. O conteúdo em destaque diz: {contexto[:180]}"
