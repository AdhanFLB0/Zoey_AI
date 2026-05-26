import pygame
import threading
import sys
import time

from audio import *

from maos import *

from hud import *

# =========================================
# DIMENSÕES
# =========================================

WIDTH  = 1100
HEIGHT = 680

# =========================================
# ESTADO GLOBAL
# =========================================

_state_lock = threading.Lock()

estado = "idle"
status = "Zoey inicializada"

zoey_ativa = False
rodando = True

modo_palma = True
modo_camera = True

input_texto = ""

historico = []

MAX_LOG = 14

# =========================================
# THREAD SAFE
# =========================================

def set_estado(v):

    global estado

    with _state_lock:
        estado = v

def get_estado():

    with _state_lock:
        return estado

def set_status(v):

    global status

    with _state_lock:
        status = v

def get_status():

    with _state_lock:
        return status

# =========================================
# LOG
# =========================================

def log(msg):

    global historico

    ts = time.strftime("%H:%M:%S")

    entrada = f"[{ts}] {msg}"

    historico.append(entrada)

    if len(historico) > MAX_LOG:
        historico = historico[-MAX_LOG:]

    print(entrada)

# =========================================
# INPUT TEXTO
# =========================================

def enviar_input():

    global input_texto

    texto = input_texto.strip()

    if not texto:
        return

    log(f"Input: {texto}")

    interpretar(
        texto.lower(),
        globals_dict,
        log,
        set_status,
        set_estado,
        falar
    )

    input_texto = ""

# =========================================
# PYGAME
# =========================================

pygame.init()

pygame.mixer.init()

tela = pygame.display.set_mode(
    (WIDTH, HEIGHT)
)

pygame.display.set_caption(
    "ZOEY CORE v2.0"
)

clock = pygame.time.Clock()

# =========================================
# FONTES
# =========================================

fonte = pygame.font.SysFont(
    "Consolas",
    20
)

fonte_pequena = pygame.font.SysFont(
    "Consolas",
    15
)

fonte_grande = pygame.font.SysFont(
    "Consolas",
    30,
    bold=True
)

fonte_titulo = pygame.font.SysFont(
    "Consolas",
    13
)

# =========================================
# GLOBALS COMPARTILHADAS
# =========================================

globals_dict = {

    "zoey_ativa": zoey_ativa,
    "rodando": rodando,
    "modo_palma": modo_palma,
    "modo_camera": modo_camera
}

# =========================================
# CALLBACK PALMA
# =========================================

def callback_palma(
    indata,
    frames,
    time_info,
    status_flags
):

    detectar_palma(
        indata,
        frames,
        time_info,
        status_flags,
        globals_dict,
        log,
        set_estado,
        set_status,
        falar,

        lambda: ouvir(
            interpretar,
            globals_dict,
            log,
            set_estado,
            set_status,
            falar
        )
    )

# =========================================
# MAIN
# =========================================

def main():

    global input_texto

    iniciar_camera(log)

    iniciar_stream(
        callback_palma,
        log
    )

    log("Zoey v2.0 inicializada")

    log("Diga 'acorda' ou clique [V]")

    while globals_dict["rodando"]:

        frame_camera = processar_camera(
            globals_dict,
            log,
            falar,

            lambda: ouvir(
                interpretar,
                globals_dict,
                log,
                set_estado,
                set_status,
                falar
            )
        )

        # =====================================
        # EVENTOS
        # =====================================

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                globals_dict["rodando"] = False

            elif event.type == pygame.KEYDOWN:

                # ESC
                if event.key == pygame.K_ESCAPE:

                    globals_dict["rodando"] = False

                # MICROFONE
                elif event.key == pygame.K_v:

                    threading.Thread(

                        target=lambda: ouvir(
                            interpretar,
                            globals_dict,
                            log,
                            set_estado,
                            set_status,
                            falar
                        ),

                        daemon=True

                    ).start()

                # PALMA
                elif event.key == pygame.K_p:

                    globals_dict["modo_palma"] = (
                        not globals_dict["modo_palma"]
                    )

                    msg = (
                        f"Palma: "
                        f"{'ON' if globals_dict['modo_palma'] else 'OFF'}"
                    )

                    set_status(msg)

                    log(msg)

                # CAMERA
                elif event.key == pygame.K_c:

                    globals_dict["modo_camera"] = (
                        not globals_dict["modo_camera"]
                    )

                    msg = (
                        f"Câmera: "
                        f"{'ON' if globals_dict['modo_camera'] else 'OFF'}"
                    )

                    set_status(msg)

                    log(msg)

                    if (
                        globals_dict["modo_camera"]
                        and camera is None
                    ):
                        iniciar_camera(log)

                # ENTER
                elif event.key == pygame.K_RETURN:

                    enviar_input()

                # BACKSPACE
                elif event.key == pygame.K_BACKSPACE:

                    input_texto = input_texto[:-1]

                # TEXTO
                else:

                    if (
                        len(input_texto) < 90
                        and event.unicode.isprintable()
                    ):
                        input_texto += event.unicode

        # =====================================
        # HUD
        # =====================================

        desenhar_hud(

            tela,
            frame_camera,

            WIDTH,
            HEIGHT,

            fonte,
            fonte_pequena,
            fonte_grande,
            fonte_titulo,

            historico,
            MAX_LOG,

            input_texto,

            get_estado(),
            get_status(),

            globals_dict
        )

        pygame.display.flip()

        clock.tick(60)

    # =====================================
    # CLEANUP
    # =====================================

    fechar_stream()

    fechar_camera()

    pygame.quit()

    sys.exit(0)

# =========================================
# START
# =========================================

if __name__ == "__main__":

    main()