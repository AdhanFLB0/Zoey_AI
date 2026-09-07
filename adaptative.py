# =========================================
# ADAPTATIVE - COMANDOS DINÂMICOS
# =========================================

import json
import os
import urllib.parse

ARQUIVO_COMANDOS = "comandos.json"

def carregar_comandos():
    """Carrega o dicionário de comandos salvos no arquivo JSON."""
    if not os.path.exists(ARQUIVO_COMANDOS):
        return {}
    try:
        with open(ARQUIVO_COMANDOS, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[ADAPTATIVE ERRO] Falha ao carregar comandos: {e}")
        return {}

def salvar_comandos(comandos):
    """Persiste o dicionário de comandos no arquivo JSON."""
    try:
        with open(ARQUIVO_COMANDOS, "w", encoding="utf-8") as f:
            json.dump(comandos, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"[ADAPTATIVE ERRO] Falha ao salvar comandos: {e}")

def aprender_novo_comando(nome, url_customizada=None):
    """
    Aprende um novo comando e associa a uma URL.
    Se o termo não contiver um domínio direto (ex: site.com), 
    gera automaticamente uma busca no Google para abrir o resultado correto.
    """
    comandos = carregar_comandos()
    nome_limpo = nome.lower().strip()

    if url_customizada:
        url_final = url_customizada
    else:
        # Se for um endereço direto sem espaços (ex: "youtube.com" ou "github.com")
        if "." in nome_limpo and " " not in nome_limpo:
            url_final = f"https://{nome_limpo}" if not nome_limpo.startswith("http") else nome_limpo
        else:
            # Para buscas dinâmicas (ex: "wiki do terraria"), formata a URL de pesquisa do Google
            termo_encoded = urllib.parse.quote(nome_limpo)
            url_final = f"https://www.google.com/search?q={termo_encoded}"

    comandos[nome_limpo] = url_final
    salvar_comandos(comandos)
    return url_final

def obter_comando(nome):
    """Retorna a URL associada a um comando previamente aprendido."""
    comandos = carregar_comandos()
    return comandos.get(nome.lower().strip())