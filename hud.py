import pygame
import math
import time
import numpy as np

from maos import *
from audio import *
from main import *
from core import *


# =========================================
# CORES
# =========================================

COR_BG      = (2,   5,  10)
COR_GRID    = (10, 20,  40)

COR_IDLE    = (0, 140, 255)
COR_OUVINDO = (0, 255, 255)
COR_PROC    = (255, 200,   0)

COR_LOG     = (70, 175,  95)

COR_VERDE   = (100, 255, 150)

COR_BRANCO  = (220, 230, 255)

# =========================================
# PARTÍCULAS
# =========================================

_particulas = []

# =========================================
# GERAR PARTÍCULA
# =========================================

def _gerar_particula(
    cx,
    cy,
    cor
):

    ang = np.random.uniform(
        0,
        2 * math.pi
    )

    vel = np.random.uniform(
        0.6,
        2.8
    )

    vida = np.random.randint(
        25,
        70
    )

    _particulas.append([

        float(cx),
        float(cy),

        math.cos(ang) * vel,
        math.sin(ang) * vel,

        vida,
        vida,

        cor
    ])

# =========================================
# ATUALIZAR PARTÍCULAS
# =========================================

def _atualizar_particulas(
    cx,
    cy,
    cor,
    estado
):

    global _particulas

    if estado in (
        "ouvindo",
        "processando"
    ):

        for _ in range(3):

            _gerar_particula(
                cx,
                cy,
                cor
            )

    _particulas = [

        [
            p[0] + p[2],
            p[1] + p[3],
            p[2],
            p[3],
            p[4] - 1,
            p[5],
            p[6]
        ]

        for p in _particulas

        if p[4] > 1
    ]

# =========================================
# DESENHAR PARTÍCULAS
# =========================================

def _desenhar_particulas(
    tela
):

    for p in _particulas:

        alpha = int(
            255 * p[4] / max(p[5], 1)
        )

        s = pygame.Surface(
            (4, 4),
            pygame.SRCALPHA
        )

        pygame.draw.circle(

            s,

            (*p[6], alpha),

            (2, 2),

            2
        )

        tela.blit(

            s,

            (
                int(p[0]) - 2,
                int(p[1]) - 2
            )
        )

# =========================================
# HUD
# =========================================

def desenhar_hud(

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

    estado,
    status,

    globals_dict
):

    tela.fill(COR_BG)

    tempo = time.time()

    # =====================================
    # COR DINÂMICA
    # =====================================

    cor = (

        COR_OUVINDO

        if estado == "ouvindo"

        else COR_PROC

        if estado == "processando"

        else COR_IDLE
    )

    # =====================================
    # GRID
    # =====================================

    for x in range(0, WIDTH, 40):

        pygame.draw.line(

            tela,

            COR_GRID,

            (x, 0),

            (x, HEIGHT)
        )

    for y in range(0, HEIGHT, 40):

        pygame.draw.line(

            tela,

            COR_GRID,

            (0, y),

            (WIDTH, y)
        )

    # =====================================
    # CAMERA
    # =====================================

    cam_x = 20
    cam_y = 20

    cam_w = 310
    cam_h = 230

    if frame_camera is not None:

        fc = pygame.transform.scale(
            frame_camera,
            (cam_w, cam_h)
        )

        tela.blit(
            fc,
            (cam_x, cam_y)
        )

        pygame.draw.rect(

            tela,

            cor,

            (
                cam_x,
                cam_y,
                cam_w,
                cam_h
            ),

            2
        )

        lbl = fonte_titulo.render(
            "[ CAM ]",
            True,
            cor
        )

        tela.blit(
            lbl,
            (cam_x + 4, cam_y + 4)
        )

    else:

        pygame.draw.rect(

            tela,

            (5, 15, 30),

            (
                cam_x,
                cam_y,
                cam_w,
                cam_h
            )
        )

        pygame.draw.rect(

            tela,

            (30, 50, 80),

            (
                cam_x,
                cam_y,
                cam_w,
                cam_h
            ),

            1
        )

        nc = fonte_pequena.render(

            "CÂMERA INDISPONÍVEL",

            True,

            (55, 80, 120)
        )

        tela.blit(

            nc,

            (
                cam_x + cam_w // 2 - nc.get_width() // 2,

                cam_y + cam_h // 2 - nc.get_height() // 2
            )
        )

    # =====================================
    # NÚCLEO CENTRAL
    # =====================================

    centro = (580, 250)

    pulso = math.sin(
        tempo * 4
    ) * 10

    raio = int(
        78 + pulso
    )

    # =====================================
    # ANÉIS
    # =====================================

    for i in range(6):

        alpha = max(
            0,
            170 - i * 28
        )

        s = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        pygame.draw.circle(

            s,

            (*cor, alpha),

            centro,

            raio + i * 18,

            1
        )

        tela.blit(
            s,
            (0, 0)
        )

    pygame.draw.circle(

        tela,

        cor,

        centro,

        raio,

        3
    )

    # =====================================
    # SCANNER
    # =====================================

    ang_scan = math.radians(
        (tempo * 90) % 360
    )

    ex = centro[0] + int(
        raio * math.cos(ang_scan)
    )

    ey = centro[1] + int(
        raio * math.sin(ang_scan)
    )

    pygame.draw.line(

        tela,

        cor,

        centro,

        (ex, ey),

        2
    )

    # =====================================
    # CRUZ CENTRAL
    # =====================================

    pygame.draw.line(

        tela,

        cor,

        (centro[0] - 14, centro[1]),

        (centro[0] + 14, centro[1]),

        1
    )

    pygame.draw.line(

        tela,

        cor,

        (centro[0], centro[1] - 14),

        (centro[0], centro[1] + 14),

        1
    )

    # =====================================
    # PARTÍCULAS
    # =====================================

    _atualizar_particulas(
        centro[0],
        centro[1],
        cor,
        estado
    )

    _desenhar_particulas(
        tela
    )

    # =====================================
    # TEXTO CENTRAL
    # =====================================

    txt_z = fonte_grande.render(
        "ZOEY",
        True,
        cor
    )

    tela.blit(

        txt_z,

        (
            centro[0] - txt_z.get_width() // 2,

            centro[1] - 14
        )
    )

    est_map = {

        "idle": "STANDBY",

        "ouvindo": "ESCUTANDO",

        "processando": "PROCESSANDO"
    }

    txt_est = fonte_pequena.render(

        est_map.get(
            estado,
            estado.upper()
        ),

        True,

        cor
    )

    tela.blit(

        txt_est,

        (
            centro[0] - txt_est.get_width() // 2,

            centro[1] + raio + 14
        )
    )

    # =====================================
    # ONDAS DE AUDIO
    # =====================================

    onda_cx = 580

    onda_y = 390

    n_barras = 38

    for i in range(n_barras):

        fase = tempo * 3 + i * 0.45

        alt = int(

            abs(math.sin(fase))

            *

            (
                22 if estado == "ouvindo"

                else 12 if estado == "processando"

                else 4
            )
        )

        xb = (

            onda_cx

            -

            (n_barras * 9) // 2

            +

            i * 9
        )

        c_onda = (

            cor

            if estado != "idle"

            else (0, 45, 95)
        )

        pygame.draw.line(

            tela,

            c_onda,

            (xb, onda_y - alt),

            (xb, onda_y + alt),

            2
        )

    # =====================================
    # CONTROLES
    # =====================================

    px = 770
    py = 18

    pygame.draw.rect(

        tela,

        (5, 14, 34),

        (
            px - 10,
            py - 10,
            320,
            130
        ),

        border_radius=8
    )

    pygame.draw.rect(

        tela,

        cor,

        (
            px - 10,
            py - 10,
            320,
            130
        ),

        1,

        border_radius=8
    )

    tela.blit(

        fonte_titulo.render(
            "─── CONTROLES ───",
            True,
            cor
        ),

        (px, py)
    )

    atalhos = [

        ("[V]", "Ativar microfone"),

        (
            "[P]",
            f"Palma: {'ON' if globals_dict['modo_palma'] else 'OFF'}"
        ),

        (
            "[C]",
            f"Câmera: {'ON' if globals_dict['modo_camera'] else 'OFF'}"
        ),

        ("[ENTER]", "Enviar texto"),

        ("[ESC]", "Sair")
    ]

    for i, (k, v) in enumerate(atalhos):

        tela.blit(

            fonte_titulo.render(

                f"{k:<10}{v}",

                True,

                COR_VERDE
            ),

            (
                px,
                py + 18 + i * 17
            )
        )

    # =====================================
    # LOG
    # =====================================

    lx = 770
    ly = 165

    lh = MAX_LOG * 16 + 22

    pygame.draw.rect(

        tela,

        (4, 13, 28),

        (
            lx - 10,
            ly - 10,
            320,
            lh
        ),

        border_radius=6
    )

    pygame.draw.rect(

        tela,

        (18, 48, 88),

        (
            lx - 10,
            ly - 10,
            320,
            lh
        ),

        1,

        border_radius=6
    )

    tela.blit(

        fonte_titulo.render(

            "─── LOG ───",

            True,

            (55, 115, 195)
        ),

        (lx, ly - 6)
    )

    for i, linha in enumerate(

        historico[-MAX_LOG:]
    ):

        tela.blit(

            fonte_titulo.render(

                linha[:46],

                True,

                COR_LOG
            ),

            (
                lx,
                ly + 12 + i * 16
            )
        )

    # =====================================
    # STATUS BAR
    # =====================================

    pygame.draw.rect(

        tela,

        (5, 15, 35),

        (
            20,
            455,
            720,
            55
        ),

        border_radius=8
    )

    pygame.draw.rect(

        tela,

        cor,

        (
            20,
            455,
            720,
            55
        ),

        1,

        border_radius=8
    )

    tela.blit(

        fonte.render(

            f"STATUS  {status}",

            True,

            cor
        ),

        (36, 463)
    )

    tela.blit(

        fonte_pequena.render(

            f"GESTO   {gesto_atual}",

            True,

            COR_VERDE
        ),

        (36, 488)
    )

    # =====================================
    # BADGE
    # =====================================

    badge = (

        "● ATIVO"

        if globals_dict["zoey_ativa"]

        else "○ STANDBY"
    )

    badge_cor = (

        (0, 255, 120)

        if globals_dict["zoey_ativa"]

        else (100, 100, 100)
    )

    tela.blit(

        fonte_pequena.render(

            badge,

            True,

            badge_cor
        ),

        (640, 463)
    )

    # =====================================
    # INPUT BOX
    # =====================================

    box_y = 520

    pygame.draw.rect(

        tela,

        (5, 15, 35),

        (
            20,
            box_y,
            1060,
            46
        ),

        border_radius=10
    )

    pygame.draw.rect(

        tela,

        cor,

        (
            20,
            box_y,
            1060,
            46
        ),

        2,

        border_radius=10
    )

    tela.blit(

        fonte_titulo.render(

            "INPUT ›",

            True,

            cor
        ),

        (
            33,
            box_y + 5
        )
    )

    cursor = (

        "|"

        if int(tempo * 2) % 2 == 0

        else " "
    )

    tela.blit(

        fonte.render(

            input_texto + cursor,

            True,

            COR_BRANCO
        ),

        (
            95,
            box_y + 12
        )
    )

    # =====================================
    # RODAPÉ
    # =====================================

    rodape = fonte_titulo.render(

        "ZOEY CORE v2.0  ·  IFMS Ponta Porã  ·  TCC 2026",

        True,

        (40, 65, 110)
    )

    tela.blit(

        rodape,

        (
            WIDTH // 2 - rodape.get_width() // 2,

            HEIGHT - 18
        )
    )

    hora_txt = fonte_titulo.render(

        time.strftime("%H:%M:%S"),

        True,

        (55, 95, 155)
    )

    tela.blit(

        hora_txt,

        (
            WIDTH - 75,

            HEIGHT - 18
        )
    )