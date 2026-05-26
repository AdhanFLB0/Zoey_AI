# =========================================
# CORE GLOBAL
# =========================================

import threading

# =========================================
# ESTADO GLOBAL
# =========================================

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
# LOCK
# =========================================

_state_lock = threading.Lock()

# =========================================
# HELPERS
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