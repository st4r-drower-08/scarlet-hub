import ctypes
import subprocess
import threading
import time
import pygetwindow as gw
from screeninfo import get_monitors
import win32api
import win32con
import win32gui
import win32ts


def sposta_su_schermo(titolo_parziale, numero_schermo):
    """Attende l'apertura della finestra e la sposta sullo schermo richiesto (1 = principale, 2 = secondario)."""
    monitors = get_monitors()
    if len(monitors) < 2:
        return  # Un solo monitor collegato

    # Ordina i monitor mettendo prima il principale (is_primary == True)
    monitors_ordinati = sorted(monitors, key=lambda m: not m.is_primary)
    idx = 0 if numero_schermo == 1 else 1
    if idx >= len(monitors_ordinati):
        return

    target_monitor = monitors_ordinati[idx]

    # Cerca la finestra appena aperta per max 12 secondi
    for _ in range(24):
        time.sleep(0.5)
        finestre = gw.getWindowsWithTitle(titolo_parziale)
        for win in finestre:
            if win.title and win.visible:
                try:
                    if win.isMaximized:
                        win.restore()
                    win.moveTo(target_monitor.x + 50, target_monitor.y + 50)
                    win.maximize()
                    return
                except Exception:
                    pass


def blocca_pc():
    """Blocca immediatamente la sessione di Windows."""
    ctypes.windll.user32.LockWorkStation()


def controlla_aggiornamenti_sistema():
    """Usa winget per verificare quanti programmi hanno aggiornamenti disponibili."""
    try:
        res = subprocess.run(
            ["winget", "upgrade"],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
            timeout=25
        )
        righe = [r for r in res.stdout.splitlines() if "winget" in r.lower() or "msstore" in r.lower()]
        if not righe:
            return "Tutti i programmi risultano aggiornati."
        return f"Ho trovato {len(righe)} aggiornamenti disponibili per le tue applicazioni."
    except Exception:
        return "Non riesco a verificare gli aggiornamenti in questo momento."


def avvia_listener_sblocco(callback_parla):
    """Crea una finestra invisibile di sistema per intercettare lo sblocco del PC (WM_WTSSESSION_CHANGE)."""
    def _loop():
        WM_WTSSESSION_CHANGE = 0x02B1
        WTS_SESSION_UNLOCK = 0x8

        def wnd_proc(hwnd, msg, wparam, lparam):
            if msg == WM_WTSSESSION_CHANGE and wparam == WTS_SESSION_UNLOCK:
                threading.Thread(
                    target=callback_parla,
                    args=("Bentornato Marco, sistema sbloccato.",),
                    daemon=True
                ).start()
            return win32gui.DefWindowProc(hwnd, msg, wparam, lparam)

        wc = win32gui.WNDCLASS()
        wc.lpfnWndProc = wnd_proc
        wc.lpszClassName = "ScarletSessionListener"
        wc.hInstance = win32api.GetModuleHandle(None)

        try:
            class_atom = win32gui.RegisterClass(wc)
            hwnd = win32gui.CreateWindow(
                class_atom, "ScarletSessionListener", 0, 0, 0, 0, 0, 0, 0, wc.hInstance, None
            )
            win32ts.WTSRegisterSessionNotification(hwnd, win32ts.NOTIFY_FOR_THIS_SESSION)
            win32gui.PumpMessages()
        except Exception:
            pass

    threading.Thread(target=_loop, daemon=True).start()