import ctypes
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# Codici tasti multimediali hardware Windows
VK_MEDIA_NEXT_TRACK = 0xB0
VK_MEDIA_PREV_TRACK = 0xB1
VK_MEDIA_PLAY_PAUSE = 0xB3

def _get_volume_interface(device_type="speaker"):
    if device_type == "speaker":
        devices = AudioUtilities.GetSpeakers()
    else:
        devices = AudioUtilities.GetMicrophone()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return ctypes.cast(interface, ctypes.POINTER(IAudioEndpointVolume))

def cambia_volume(delta_percentuale):
    """Alza o abbassa il volume di una percentuale esatta (es. +10 o -10)."""
    try:
        volume = _get_volume_interface("speaker")
        attuale = volume.GetMasterVolumeLevelScalar()  # Valore tra 0.0 e 1.0
        nuovo = max(0.0, min(1.0, attuale + (delta_percentuale / 100.0)))
        volume.SetMasterVolumeLevelScalar(nuovo, None)
        return round(nuovo * 100)
    except Exception as e:
        print(f"Errore volume: {e}")
        return None

def imposta_muto_casse(stato_muto=True):
    try:
        volume = _get_volume_interface("speaker")
        volume.SetMute(1 if stato_muto else 0, None)
        return True
    except Exception:
        return False

def muta_microfono(stato_muto=True):
    """Muta o smuta il microfono predefinito di Windows."""
    try:
        mic = _get_volume_interface("mic")
        mic.SetMute(1 if stato_muto else 0, None)
        return True
    except Exception as e:
        print(f"Errore microfono: {e}")
        return False

def comando_media(azione):
    """Invia tasti multimediali universali a qualsiasi player attivo."""
    mappa = {
        "prossima": VK_MEDIA_NEXT_TRACK,
        "precedente": VK_MEDIA_PREV_TRACK,
        "pausa": VK_MEDIA_PLAY_PAUSE,
        "riprendi": VK_MEDIA_PLAY_PAUSE
    }
    codice = mappa.get(azione)
    if codice:
        ctypes.windll.user32.keybd_event(codice, 0, 0, 0)
        ctypes.windll.user32.keybd_event(codice, 0, 2, 0)
        return True
    return False