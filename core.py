# =========================================
# CORE GLOBAL
# =========================================

import threading

# =========================================
# ESTADO GLOBAL
# =========================================

estado = "idle"
status = "Zoey inicializada"
mic_ativo = True  # True = Microfone ligado por padrão | False = Mutado

zoey_ativa = False
rodando = True
modo_camera = True

input_texto = ""
historico = []
MAX_LOG = 14

# =========================================
# LOCK (THREAD-SAFETY)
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

def alternar_mic():
    global mic_ativo
    with _state_lock:
        mic_ativo = not mic_ativo
        return mic_ativo

def is_mic_ativo():
    with _state_lock:
        return mic_ativo

def set_status(v):
    global status
    with _state_lock:
        status = v

def get_status():
    with _state_lock:
        return status