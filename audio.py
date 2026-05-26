import speech_recognition as sr
import sounddevice as sd
import numpy as np
import threading
import webbrowser
import subprocess
import edge_tts
import asyncio
import tempfile
import pygame
import time
import os
from core import *
# =========================================
# RECONHECIMENTO DE VOZ
# =========================================

r = sr.Recognizer()

_ouvindo = False
_ouv_lock = threading.Lock()

# =========================================
# VOZ EDGE TTS
# =========================================

_falar_lock = threading.Lock()

VOZ_ZOEY = "pt-BR-FranciscaNeural"

ultimo_falar = 0
COOLDOWN_FALA = 0.4

# =========================================
# STREAM ÁUDIO
# =========================================

_stream = None

# =========================================
# DETECÇÃO PALMA
# =========================================

ultimo_som = 0.0
DEBOUNCE = 0.6

# =========================================
# COMANDOS DINÂMICOS
# =========================================

comandos_dinamicos = {
    "youtube": "https://youtube.com",
    "google": "https://google.com",
    "github": "https://github.com",
    "chatgpt": "https://chat.openai.com",
    "wikipedia": "https://pt.wikipedia.org"
}

# =========================================
# EDGE TTS
# =========================================

async def falar_async(texto, log):

    global ultimo_falar

    agora = time.time()

    if agora - ultimo_falar < COOLDOWN_FALA:
        return

    ultimo_falar = agora

    try:

        communicate = edge_tts.Communicate(
            text=texto,
            voice=VOZ_ZOEY,
            rate="-10%",
            pitch="-2Hz"
        )

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".mp3"
        ) as fp:

            temp_audio = fp.name

        await communicate.save(temp_audio)

        pygame.mixer.music.load(temp_audio)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)

        pygame.mixer.music.unload()

        os.remove(temp_audio)

    except Exception as e:
        log(f"[EDGE TTS ERRO] {e}")

# =========================================
# FALAR
# =========================================

def falar(texto, log):

    def run():

        with _falar_lock:

            asyncio.run(
                falar_async(texto, log)
            )

    threading.Thread(
        target=run,
        daemon=True
    ).start()

# =========================================
# APRENDER COMANDO
# =========================================

def aprender_comando(
    texto,
    log,
    set_status,
    falar
):

    texto = texto.lower().strip()

    gatilhos = [
        "abrir ",
        "abre ",
        "acessar ",
        "acessa ",
        "entrar no ",
        "entra no "
    ]

    for gatilho in gatilhos:

        if texto.startswith(gatilho):

            alvo = texto.replace(gatilho, "").strip()

            if alvo == "":
                return False

            alvo_url = alvo.replace(" ", "")

            url = f"https://www.{alvo_url}.com"

            comandos_dinamicos[alvo] = url

            log(f"Novo comando aprendido: {alvo}")

            set_status(f"Aprendido: {alvo}")

            falar(f"Aprendi o comando para {alvo}", log)

            try:

                webbrowser.open(url)

                log(f"Abrindo automaticamente: {url}")

            except Exception as e:

                log(f"Erro web: {e}")

            return True

    return False

# =========================================
# ABRIR APP
# =========================================

def abrir_app(
    nome,
    log,
    set_status,
    falar
):

    caminhos = {

        "vscode": [
            r"C:\Program Files\Microsoft VS Code\Code.exe",
            os.path.expandvars(
                r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"
            ),
            "code"
        ],

        "notepad": [
            "notepad.exe"
        ],

        "calculadora": [
            "calc.exe"
        ],

        "explorer": [
            "explorer.exe"
        ]
    }

    for cmd in caminhos.get(nome, []):

        try:

            if os.path.isfile(cmd):

                subprocess.Popen([cmd])

            else:

                subprocess.Popen(
                    cmd,
                    shell=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )

            set_status(f"{nome} aberto")

            log(f"Abriu: {nome}")

            falar(f"Abrindo {nome}", log)

            return

        except Exception:
            continue

    set_status(f"{nome} não encontrado")

    log(f"Erro ao abrir: {nome}")

    falar(f"Não encontrei o aplicativo {nome}", log)

# =========================================
# INTERPRETAR
# =========================================

def interpretar(
    texto,
    globals_dict,
    log,
    set_status,
    set_estado,
    falar
):

    texto = texto.strip().lower()

    # =====================================
    # ATIVAÇÃO
    # =====================================

    if any(
        p in texto
        for p in (
            "acorda",
            "acorde",
            "zoey acorda",
            "oi zoey",
            "hey zoey"
        )
    ):

        globals_dict["zoey_ativa"] = True

        set_status("Sistema ativado")

        log("Zoey ativada")

        falar("Estou online. Como posso ajudar?", log)

        return

    # =====================================
    # STANDBY
    # =====================================

    if not globals_dict["zoey_ativa"]:

        log("Zoey em standby")

        return

    # =====================================
    # COMANDOS DINÂMICOS
    # =====================================

    for nome, url in comandos_dinamicos.items():

        if nome in texto:

            log(f"Abrindo comando aprendido: {nome}")

            set_status(f"Abrindo {nome}")

            falar(f"Abrindo {nome}", log)

            try:
                webbrowser.open(url)

            except Exception as e:
                log(f"Erro navegador: {e}")

            return

    # =====================================
    # PESQUISAS
    # =====================================

    for prefixo in (
        "pesquisar ",
        "pesquisa ",
        "buscar ",
        "busca ",
        "procurar "
    ):

        if texto.startswith(prefixo):

            termo = texto[len(prefixo):].strip()

            if termo:

                url = (
                    "https://google.com/search?q="
                    + termo.replace(" ", "+")
                )

                webbrowser.open(url)

                falar(f"Pesquisando {termo}", log)

                set_status(f"Pesquisando {termo}")

                log(f"Pesquisa: {termo}")

            return

    # =====================================
    # APPS
    # =====================================

    if "vscode" in texto or "vs code" in texto:
        abrir_app("vscode", log, set_status, falar)
        return

    if "bloco de notas" in texto or "notepad" in texto:
        abrir_app("notepad", log, set_status, falar)
        return

    if "calculadora" in texto:
        abrir_app("calculadora", log, set_status, falar)
        return

    if "explorador" in texto:
        abrir_app("explorer", log, set_status, falar)
        return

    # =====================================
    # CONTROLE
    # =====================================

    if any(
        p in texto
        for p in (
            "dorme",
            "desativar",
            "modo standby"
        )
    ):

        globals_dict["zoey_ativa"] = False

        set_status("Standby")

        log("Zoey em standby")

        falar("Entrando em standby", log)

        return

    if any(
        p in texto
        for p in (
            "desligar",
            "encerrar zoey",
            "sair"
        )
    ):

        falar("Encerrando Zoey", log)

        log("Sistema encerrando")

        def _sair():

            time.sleep(1.5)

            globals_dict["rodando"] = False

        threading.Thread(
            target=_sair,
            daemon=True
        ).start()

        return

    # =====================================
    # HORA
    # =====================================

    if "hora" in texto:

        hora = time.strftime("%H horas e %M minutos")

        falar(f"São {hora}", log)

        set_status(hora)

        log(hora)

        return

    # =====================================
    # DATA
    # =====================================

    if "data" in texto or "dia" in texto:

        data = time.strftime("%d/%m/%Y")

        falar(f"Hoje é {data}", log)

        set_status(data)

        log(data)

        return

    # =====================================
    # APRENDIZADO
    # =====================================

    aprendeu = aprender_comando(
        texto,
        log,
        set_status,
        falar
    )

    if aprendeu:
        return

    # =====================================
    # FALLBACK
    # =====================================

    falar("Comando não reconhecido", log)

    set_status("Comando desconhecido")

    log(f"Não reconhecido: {texto}")

# =========================================
# OUVIR
# =========================================

def ouvir(
    interpretar_callback,
    globals_dict,
    log,
    set_estado,
    set_status,
    falar
):

    global _ouvindo

    with _ouv_lock:

        if _ouvindo:
            return

        _ouvindo = True

    set_estado("ouvindo")
    set_status("Escutando...")
    log("Microfone ativado")

    try:

        with sr.Microphone() as source:

            r.adjust_for_ambient_noise(
                source,
                duration=0.4
            )

            audio = r.listen(
                source,
                timeout=6,
                phrase_time_limit=8
            )

        set_estado("processando")
        set_status("Processando voz...")
        log("Processando áudio...")

        texto = r.recognize_google(
            audio,
            language="pt-BR"
        ).lower()

        log(f"Você disse: {texto}")

        interpretar_callback(
            texto,
            globals_dict,
            log,
            set_status,
            set_estado,
            falar
        )

    except sr.WaitTimeoutError:

        set_status("Tempo esgotado")
        log("Nenhuma fala detectada")

    except sr.UnknownValueError:

        set_status("Não entendi")
        log("Áudio ininteligível")

    except sr.RequestError as e:

        set_status("Sem internet/STT")
        log(f"Erro STT: {e}")

    except Exception as e:

        set_status("Erro no microfone")
        log(f"Erro voz: {e}")

    finally:

        set_estado("idle")

        with _ouv_lock:
            _ouvindo = False

# =========================================
# DETECTAR PALMA
# =========================================

def detectar_palma(
    indata,
    frames,
    time_info,
    status_flags,
    globals_dict,
    log,
    set_estado,
    set_status,
    falar,
    ouvir_callback
):

    global ultimo_som

    if not globals_dict["modo_palma"]:
        return

    try:

        audio = indata[:, 0]

        energia = float(np.sum(audio ** 2))

        pico = float(np.max(np.abs(audio)))

        derivada = float(np.mean(np.abs(np.diff(audio))))

    except Exception:
        return

    if not (
        energia > 0.05 and
        pico > 0.08 and
        derivada > 0.004
    ):
        return

    agora = time.time()

    if agora - ultimo_som < DEBOUNCE:
        return

    ultimo_som = agora

    log("👏 Palma detectada")

    globals_dict["zoey_ativa"] = True

    set_estado("ouvindo")

    set_status("Palma detectada")

    falar("Ativada", log)

    threading.Thread(
        target=ouvir_callback,
        daemon=True
    ).start()

# =========================================
# INICIAR STREAM
# =========================================

def iniciar_stream(callback, log):

    global _stream

    try:

        _stream = sd.InputStream(
            channels=1,
            samplerate=44100,
            blocksize=1024,
            dtype="float32",
            callback=callback,
        )

        _stream.start()

        log("Stream de áudio iniciado")

    except Exception as e:

        log(f"Stream de áudio indisponível: {e}")

# =========================================
# FECHAR STREAM
# =========================================

def fechar_stream():

    global _stream

    if _stream is not None:

        try:

            _stream.stop()
            _stream.close()

        except Exception:
            pass