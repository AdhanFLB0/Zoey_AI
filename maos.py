import cv2
import pygame
import mediapipe as mp
import numpy as np
import threading
import time
import webbrowser
import math
import sys

# =========================================
# CAMERA
# =========================================

camera = None

_cam_lock = threading.Lock()

# =========================================
# MEDIAPIPE
# =========================================

mp_hands = mp.solutions.hands

mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(

    static_image_mode=False,

    max_num_hands=2,

    min_detection_confidence=0.6,

    min_tracking_confidence=0.6
)

# =========================================
# PERFORMANCE
# =========================================

ultimo_gesto_tempo = 0

ultimo_frame_processado = 0

FRAME_INTERVALO = 0.05

COOLDOWN_GESTO = 2.0

# =========================================
# VISÃO
# =========================================

gesto_atual = "Nenhum"

comando_gesto = ""

rastros_mao = []

# =========================================
# INICIAR CAMERA
# =========================================

def iniciar_camera(log):

    global camera

    try:

        cam = cv2.VideoCapture(
            0,
            cv2.CAP_DSHOW if sys.platform == "win32"
            else cv2.CAP_ANY
        )

        cam.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            1280
        )

        cam.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            720
        )

        if cam.isOpened():

            camera = cam

            log("Câmera iniciada")

        else:

            cam.release()

            log("Câmera não disponível")

    except Exception as e:

        log(f"Erro câmera: {e}")

# =========================================
# FECHAR CAMERA
# =========================================

def fechar_camera():

    global camera

    if camera is not None:

        try:

            camera.release()

        except Exception:
            pass

# =========================================
# CONTAR DEDOS
# =========================================

def contar_dedos(hand_landmarks):

    dedos = []

    tips = [4, 8, 12, 16, 20]

    # Polegar
    if (
        hand_landmarks.landmark[tips[0]].x
        <
        hand_landmarks.landmark[tips[0] - 1].x
    ):

        dedos.append(1)

    else:

        dedos.append(0)

    # Outros dedos
    for i in range(1, 5):

        if (
            hand_landmarks.landmark[tips[i]].y
            <
            hand_landmarks.landmark[tips[i] - 2].y
        ):

            dedos.append(1)

        else:

            dedos.append(0)

    return dedos.count(1)

# =========================================
# DETECTAR GESTOS
# =========================================

def detectar_gesto(
    frame,
    globals_dict,
    log,
    falar,
    ouvir_callback
):

    global gesto_atual
    global comando_gesto
    global rastros_mao
    global ultimo_gesto_tempo

    agora = time.time()

    try:

        altura, largura = frame.shape[:2]

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        resultado = hands.process(rgb)

        gesto_atual = "Nenhum"

        comando_gesto = ""

        if resultado.multi_hand_landmarks:

            for hand_landmarks in resultado.multi_hand_landmarks:

                # =====================================
                # DESENHAR LANDMARKS
                # =====================================

                mp_draw.draw_landmarks(

                    frame,

                    hand_landmarks,

                    mp_hands.HAND_CONNECTIONS,

                    mp_draw.DrawingSpec(
                        color=(0,255,180),
                        thickness=2,
                        circle_radius=3
                    ),

                    mp_draw.DrawingSpec(
                        color=(0,120,255),
                        thickness=2
                    )
                )

                # =====================================
                # CENTRO DA MÃO
                # =====================================

                x_list = []

                y_list = []

                for lm in hand_landmarks.landmark:

                    x = int(lm.x * largura)

                    y = int(lm.y * altura)

                    x_list.append(x)

                    y_list.append(y)

                centro_x = int(sum(x_list) / len(x_list))

                centro_y = int(sum(y_list) / len(y_list))

                # =====================================
                # RASTRO
                # =====================================

                rastros_mao.append(
                    (centro_x, centro_y)
                )

                if len(rastros_mao) > 25:

                    rastros_mao.pop(0)

                for i in range(1, len(rastros_mao)):

                    cv2.line(

                        frame,

                        rastros_mao[i - 1],

                        rastros_mao[i],

                        (255, 180, 0),

                        2
                    )

                # =====================================
                # SCANNER
                # =====================================

                cv2.circle(

                    frame,

                    (centro_x, centro_y),

                    12,

                    (0,255,255),

                    -1
                )

                cv2.line(

                    frame,

                    (0, centro_y),

                    (largura, centro_y),

                    (0,120,255),

                    1
                )

                cv2.line(

                    frame,

                    (centro_x, 0),

                    (centro_x, altura),

                    (0,120,255),

                    1
                )

                # =====================================
                # DEDOS
                # =====================================

                dedos = contar_dedos(
                    hand_landmarks
                )

                # =====================================
                # GESTOS
                # =====================================

                if dedos >= 4:

                    gesto_atual = "Mão Aberta"

                    comando_gesto = "ATIVAR"

                    if (
                        agora - ultimo_gesto_tempo
                        >
                        COOLDOWN_GESTO
                    ):

                        ultimo_gesto_tempo = agora

                        globals_dict["zoey_ativa"] = True

                        falar(
                            "Sistema ativado",
                            log
                        )

                        log("Gesto -> Ativar")

                elif dedos == 0:

                    gesto_atual = "Punho Fechado"

                    comando_gesto = "STANDBY"

                    if (
                        agora - ultimo_gesto_tempo
                        >
                        COOLDOWN_GESTO
                    ):

                        ultimo_gesto_tempo = agora

                        globals_dict["zoey_ativa"] = False

                        falar(
                            "Modo standby",
                            log
                        )

                        log("Gesto -> Standby")

                elif dedos == 1:

                    gesto_atual = "1 Dedo"

                    comando_gesto = "OUVIR"

                    if (
                        agora - ultimo_gesto_tempo
                        >
                        COOLDOWN_GESTO
                    ):

                        ultimo_gesto_tempo = agora

                        threading.Thread(
                            target=ouvir_callback,
                            daemon=True
                        ).start()

                        log("Gesto -> Ouvir")

                elif dedos == 2:

                    gesto_atual = "2 Dedos"

                    comando_gesto = "GOOGLE"

                    if (
                        agora - ultimo_gesto_tempo
                        >
                        COOLDOWN_GESTO
                    ):

                        ultimo_gesto_tempo = agora

                        webbrowser.open(
                            "https://google.com"
                        )

                        falar(
                            "Abrindo Google",
                            log
                        )

                        log("Gesto -> Google")

                elif dedos == 3:

                    gesto_atual = "3 Dedos"

                    comando_gesto = "YOUTUBE"

                    if (
                        agora - ultimo_gesto_tempo
                        >
                        COOLDOWN_GESTO
                    ):

                        ultimo_gesto_tempo = agora

                        webbrowser.open(
                            "https://youtube.com"
                        )

                        falar(
                            "Abrindo YouTube",
                            log
                        )

                        log("Gesto -> YouTube")

                else:

                    gesto_atual = "Mão Detectada"

                # =====================================
                # HUD TEXTO
                # =====================================

                cv2.putText(

                    frame,

                    f"GESTO: {gesto_atual}",

                    (20, 35),

                    cv2.FONT_HERSHEY_SIMPLEX,

                    0.7,

                    (0,255,180),

                    2
                )

                cv2.putText(

                    frame,

                    f"CMD: {comando_gesto}",

                    (20, 70),

                    cv2.FONT_HERSHEY_SIMPLEX,

                    0.7,

                    (255,120,255),

                    2
                )

                cv2.putText(

                    frame,

                    f"DEDOS: {dedos}",

                    (20, 105),

                    cv2.FONT_HERSHEY_SIMPLEX,

                    0.7,

                    (255,255,0),

                    2
                )

        else:

            gesto_atual = "Sem detecção"

            rastros_mao.clear()

    except Exception as e:

        gesto_atual = "Erro câmera"

        print(e)

# =========================================
# PROCESSAR CAMERA
# =========================================

def processar_camera(
    globals_dict,
    log,
    falar,
    ouvir_callback
):

    global camera
    global ultimo_frame_processado

    agora = time.time()

    if (
        not globals_dict["modo_camera"]
        or camera is None
    ):
        return None

    with _cam_lock:

        sucesso, frame = camera.read()

    if not sucesso or frame is None:
        return None

    # =====================================
    # AJUSTES
    # =====================================

    frame = cv2.flip(
        frame,
        1
    )

    frame = cv2.GaussianBlur(
        frame,
        (3, 3),
        0
    )

    frame = cv2.convertScaleAbs(
        frame,
        alpha=1.15,
        beta=10
    )

    # =====================================
    # DETECÇÃO
    # =====================================

    if (
        agora - ultimo_frame_processado
        >=
        FRAME_INTERVALO
    ):

        detectar_gesto(
            frame,
            globals_dict,
            log,
            falar,
            ouvir_callback
        )

        ultimo_frame_processado = agora

    # =====================================
    # OVERLAY
    # =====================================

    overlay = frame.copy()

    h, w, _ = frame.shape

    for i in range(0, w, 40):

        cv2.line(

            overlay,

            (i, 0),

            (i, h),

            (0, 60, 120),

            1
        )

    for j in range(0, h, 40):

        cv2.line(

            overlay,

            (0, j),

            (w, j),

            (0, 60, 120),

            1
        )

    frame = cv2.addWeighted(

        overlay,

        0.15,

        frame,

        0.85,

        0
    )

    # =====================================
    # TEXTO
    # =====================================

    cv2.putText(

        frame,

        "ZOEY VISION AI",

        (15, h - 20),

        cv2.FONT_HERSHEY_SIMPLEX,

        0.7,

        (0,255,180),

        2
    )

    # =====================================
    # CONVERSÃO PYGAME
    # =====================================

    frame_rgb = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    frame_rot = np.flipud(
        np.rot90(frame_rgb)
    )

    surface = pygame.surfarray.make_surface(
        frame_rot
    )

    return surface