# =========================================
# MAIN - PONTO DE ENTRADA DO SISTEMA
# =========================================

import sys
import time
import threading
import pygame

from core import *
from audio import *
from maos import *
from hud import *

WIDTH  = 1100
HEIGHT = 680

zoey_ativa = False
rodando = True
modo_camera = True

input_texto = ""
historico = []
MAX_LOG = 14

def log(msg):
    global historico
    ts = time.strftime("%H:%M:%S")
    entrada = f"[{ts}] {msg}"

    historico.append(entrada)

    if len(historico) > MAX_LOG:
        historico = historico[-MAX_LOG:]

    print(entrada)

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

pygame.init()
pygame.mixer.init()

tela = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ZOEY CORE v2.0")
clock = pygame.time.Clock()

fonte = pygame.font.SysFont("Consolas", 20)
fonte_pequena = pygame.font.SysFont("Consolas", 15)
fonte_grande = pygame.font.SysFont("Consolas", 30, bold=True)
fonte_titulo = pygame.font.SysFont("Consolas", 13)

globals_dict = {
    "zoey_ativa": zoey_ativa,
    "rodando": rodando,
    "modo_camera": modo_camera
}

def main():
    global input_texto

    iniciar_camera(log)
    log("Zoey v2.0 inicializada")
    log("Microfone ativo. Pressione [V] para mutar/desmutar")

    threading.Thread(
        target=loop_escuta,
        args=(globals_dict, log, set_estado, set_status, falar),
        daemon=True
    ).start()

    while globals_dict["rodando"]:
        frame_camera = processar_camera(
            globals_dict,
            log,
            falar,
            lambda: None
        )

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                globals_dict["rodando"] = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    globals_dict["rodando"] = False

                elif event.key == pygame.K_v:
                    ativo = alternar_mic()
                    status_mic = "LIGADO" if ativo else "MUTADO"
                    set_status(f"Microfone: {status_mic}")
                    log(f"Microfone {status_mic}")

                elif event.key == pygame.K_c:
                    globals_dict["modo_camera"] = not globals_dict["modo_camera"]
                    msg = f"Câmera: {'ON' if globals_dict['modo_camera'] else 'OFF'}"
                    set_status(msg)
                    log(msg)

                    if globals_dict["modo_camera"] and camera is None:
                        iniciar_camera(log)

                elif event.key == pygame.K_RETURN:
                    enviar_input()

                elif event.key == pygame.K_BACKSPACE:
                    input_texto = input_texto[:-1]

                else:
                    if len(input_texto) < 90 and event.unicode.isprintable():
                        input_texto += event.unicode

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

    fechar_camera()
    pygame.quit()
    sys.exit(0)

if __name__ == "__main__":
    main()