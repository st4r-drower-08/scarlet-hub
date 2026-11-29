import datetime
import glob
import os
import re
import subprocess
import threading
import urllib.parse
import urllib.request
import json
import webbrowser
import speech_recognition as sr
from gtts import gTTS
import pygame

# Importazione moduli personalizzati
import audio_media
import sistema_schermi
import ai_relazioni

pygame.mixer.init()

WAKE_WORDS = ["scarlet", "scarlett", "ehi scarlet", "hey scarlet", "hei scarlet"]

NUMERI_PAROLE = {
    "uno": 1, "una": 1, "due": 2, "tre": 3, "quattro": 4, "cinque": 5,
    "sei": 6, "sette": 7, "otto": 8, "nove": 9, "dieci": 10
}

def scrivi_log(messaggio):
    """Salva un log nella cartella dello script per diagnosticare eventuali problemi in background."""
    try:
        cartella = os.path.dirname(os.path.abspath(__file__))
        percorso_log = os.path.join(cartella, "scarlet_debug.log")
        ora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(percorso_log, "a", encoding="utf-8") as f:
            f.write(f"[{ora}] {messaggio}\n")
    except Exception:
        pass

def parla(testo):
    print(f"🤖 Scarlet: {testo}")
    scrivi_log(f"Scarlet dice: {testo}")
    cartella = os.path.dirname(os.path.abspath(__file__))
    filename = os.path.join(cartella, "temp_voce.mp3")
    try:
        tts = gTTS(text=testo, lang='it', slow=False)
        tts.save(filename)
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
        pygame.mixer.music.unload()
        if os.path.exists(filename):
            os.remove(filename)
    except Exception as e:
        scrivi_log(f"Errore audio: {e}")

def ascolta():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = False
    with sr.Microphone() as source:
        print("\n🎤 In ascolto...")
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            testo = recognizer.recognize_google(audio, language="it-IT")
            print(f"🗣️ Tu: {testo}")
            scrivi_log(f"Utente dice: {testo}")
            return testo.lower()
        except Exception:
            return ""

def avvia_app_windows(nome_o_uri):
    """
    Metodo universale per avviare qualsiasi programma su Windows 10/11:
    1. Percorsi diretti noti (Spotify desktop/Store, Discord, Steam, Chrome)
    2. Protocolli URI espliciti (es. steam://open/downloads)
    3. App UWP / Microsoft Store tramite Get-StartApps e shell:AppsFolder
    4. Collegamenti (.lnk) nel Menu Start e sul Desktop
    5. Fallback tramite cmd /c start
    """
    target = nome_o_uri.strip()
    target_lower = target.lower()
    scrivi_log(f"Tentativo avvio app: {target}")

    # 1. Percorsi diretti per app critiche
    percorsi_diretti = {
        "spotify": [
            os.path.expandvars(r"%APPDATA%\Spotify\Spotify.exe"),
            os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WindowsApps\Spotify.exe"),
        ],
        "discord": [
            os.path.expandvars(r"%LOCALAPPDATA%\Discord\Update.exe"),
        ],
        "steam": [
            r"C:\Program Files (x86)\Steam\steam.exe",
            r"C:\Program Files\Steam\steam.exe",
        ],
        "chrome": [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
    }

    for chiave, lista_exe in percorsi_diretti.items():
        if chiave in target_lower:
            for exe in lista_exe:
                if os.path.exists(exe):
                    scrivi_log(f"Trovato eseguibile diretto: {exe}")
                    if chiave == "discord" and exe.endswith("Update.exe"):
                        subprocess.Popen([exe, "--processStart", "Discord.exe"])
                    else:
                        subprocess.Popen([exe])
                    return True

    # 2. Protocolli URI espliciti
    if "://" in target:
        subprocess.Popen(f'cmd /c start "" "{target}"', shell=True)
        scrivi_log(f"Avviato protocollo URI: {target}")
        return True

    # 3. Cerca tra tutte le app installate in Windows tramite PowerShell
    try:
        ps_script = (
            f"$app = Get-StartApps | Where-Object {{ $_.Name -like '*{target}*' }} | Select-Object -First 1; "
            f"if ($app) {{ Start-Process explorer.exe ('shell:AppsFolder\\' + $app.AppID); exit 0 }} else {{ exit 1 }}"
        )
        res = subprocess.run(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        if res.returncode == 0:
            scrivi_log(f"Avviata tramite Get-StartApps: {target}")
            return True
    except Exception as e:
        scrivi_log(f"Errore Get-StartApps: {e}")

    # 4. Cerca collegamenti .lnk nel Menu Start o sul Desktop
    cartelle_lnk = [
        os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\**\*.lnk"),
        os.path.expandvars(r"%PROGRAMDATA%\Microsoft\Windows\Start Menu\Programs\**\*.lnk"),
        os.path.expandvars(r"%USERPROFILE%\Desktop\*.lnk")
    ]
    for pattern in cartelle_lnk:
        for file_lnk in glob.glob(pattern, recursive=True):
            nome_file = os.path.splitext(os.path.basename(file_lnk))[0].lower()
            if target_lower in nome_file:
                scrivi_log(f"Avviato collegamento .lnk: {file_lnk}")
                os.startfile(file_lnk)
                return True

    # 5. Ultimo tentativo con comando di sistema standard
    try:
        subprocess.Popen(f'cmd /c start "" "{target}"', shell=True)
        scrivi_log(f"Avviato tramite cmd start: {target}")
        return True
    except Exception as e:
        scrivi_log(f"Fallito avvio {target}: {e}")
        return False

def estrai_step_volume(comando):
    """Cerca un numero (in cifre o parole) dopo 'di'. Default = 1 (10%)."""
    match = re.search(r'\bdi\s+(\w+)', comando)
    if match:
        val = match.group(1)
        if val.isdigit():
            return int(val)
        return NUMERI_PAROLE.get(val, 1)
    return 1

# ==========================================
# GESTIONE COMANDI
# ==========================================
def gestisci_comandi_locali(comando):
    # --- MICROFONO (MUTAMI / SMUTAMI) ---
    if "mutami" in comando or "muta il microfono" in comando or "disattiva microfono" in comando:
        parla("Microfono disattivato.")
        audio_media.muta_microfono(True)
        return True
    if "smutami" in comando or "riattiva microfono" in comando or "attiva microfono" in comando:
        audio_media.muta_microfono(False)
        parla("Microfono riattivato.")
        return True

    # --- VOLUME MATEMATICO (1 = 10%) ---
    if "alza" in comando and "volume" in comando:
        step = estrai_step_volume(comando)
        nuovo_vol = audio_media.cambia_volume(step * 10)
        if nuovo_vol is not None:
            parla(f"Volume al {nuovo_vol} percento.")
        return True

    if "abbassa" in comando and "volume" in comando:
        step = estrai_step_volume(comando)
        nuovo_vol = audio_media.cambia_volume(-(step * 10))
        if nuovo_vol is not None:
            parla(f"Volume al {nuovo_vol} percento.")
        return True

    if "muto" in comando or "silenzia" in comando:
        audio_media.imposta_muto_casse(True)
        return True
    if "riattiva audio" in comando or "togli muto" in comando:
        audio_media.imposta_muto_casse(False)
        parla("Audio riattivato.")
        return True

    # --- CONTROLLO MUSICA UNIVERSALE ---
    if any(p in comando for p in ["prossima canzone", "cambia canzone", "brano successivo", "avanti"]):
        audio_media.comando_media("prossima")
        return True
    if any(p in comando for p in ["canzone precedente", "torna indietro", "brano precedente"]):
        audio_media.comando_media("precedente")
        return True
    if "ripeti canzone" in comando or "ricomincia canzone" in comando:
        audio_media.comando_media("precedente")
        audio_media.comando_media("precedente")
        return True
    if any(p in comando for p in ["metti in pausa", "ferma la musica", "pausa musica"]):
        audio_media.comando_media("pausa")
        return True
    if any(p in comando for p in ["riprendi musica", "continua musica", "play"]):
        audio_media.comando_media("riprendi")
        return True

    # --- RELAZIONI CON IA ---
    if "relazione" in comando:
        match = re.search(r'relazione\s+(.+)', comando)
        richiesta_completa = match.group(1).strip() if match else "argomento richiesto"
        parla(f"Ricevuto. Preparo la relazione {richiesta_completa}. Ti avviso appena è pronta.")
        
        def _task_ai():
            esito = ai_relazioni.genera_relazione(richiesta_completa)
            parla(esito)
            
        threading.Thread(target=_task_ai, daemon=True).start()
        return True

    # --- AGGIORNAMENTI ---
    if "aggiornamenti" in comando or "aggiornamento" in comando:
        if "steam" in comando:
            parla("Apro la sezione download di Steam per controllare gli aggiornamenti.")
            avvia_app_windows("steam://open/downloads")
            return True
        elif "epic" in comando:
            parla("Apro Epic Games Launcher.")
            avvia_app_windows("com.epicgames.launcher://")
            return True
        else:
            parla("Controllo gli aggiornamenti disponibili sul sistema, un attimo.")
            risultato = sistema_schermi.controlla_aggiornamenti_sistema()
            parla(risultato)
            return True

    # --- APERTURA APP CON SUPPORTO DOPPIO SCHERMO ---
    if "apri" in comando or "avvia" in comando:
        schermo_target = None
        if "secondo schermo" in comando or "schermo due" in comando or "schermo 2" in comando:
            schermo_target = 2
        elif "primo schermo" in comando or "schermo uno" in comando or "schermo 1" in comando:
            schermo_target = 1

        cmd_pulito = re.sub(r'(sul|nel)\s+(primo|secondo)\s+schermo|schermo\s+[12]', '', comando).strip()

        app_lanciata = None
        titolo_finestra = None

        if "spotify" in cmd_pulito:
            avvia_app_windows("spotify")
            app_lanciata, titolo_finestra = "Spotify", "Spotify"
        elif "discord" in cmd_pulito:
            avvia_app_windows("discord")
            app_lanciata, titolo_finestra = "Discord", "Discord"
        elif "steam" in cmd_pulito:
            avvia_app_windows("steam")
            app_lanciata, titolo_finestra = "Steam", "Steam"
        elif "chrome" in cmd_pulito or "browser" in cmd_pulito:
            avvia_app_windows("chrome")
            app_lanciata, titolo_finestra = "Google Chrome", "Chrome"
        elif "youtube" in cmd_pulito:
            webbrowser.open("https://www.youtube.com")
            app_lanciata, titolo_finestra = "YouTube", "YouTube"
        elif "crunchyroll" in cmd_pulito:
            webbrowser.open("https://www.crunchyroll.com")
            app_lanciata, titolo_finestra = "Crunchyroll", "Crunchyroll"
        elif "netflix" in cmd_pulito:
            webbrowser.open("https://www.netflix.com")
            app_lanciata, titolo_finestra = "Netflix", "Netflix"
        elif "fortnite" in cmd_pulito:
            avvia_app_windows("com.epicgames.launcher://apps/Fortnite?action=launch")
            app_lanciata, titolo_finestra = "Fortnite", "Fortnite"
        elif "calcolatrice" in cmd_pulito:
            avvia_app_windows("calc")
            app_lanciata, titolo_finestra = "Calcolatrice", "Calcolatrice"
        elif "blocco note" in cmd_pulito:
            avvia_app_windows("notepad")
            app_lanciata, titolo_finestra = "Blocco note", "Blocco note"
        else:
            nome_app = re.sub(r'^(apri|avvia)\s+', '', cmd_pulito).strip()
            if nome_app:
                avvia_app_windows(nome_app)
                app_lanciata, titolo_finestra = nome_app, nome_app

        if app_lanciata:
            if schermo_target:
                parla(f"Apro {app_lanciata} sullo schermo {schermo_target}.")
                threading.Thread(
                    target=sistema_schermi.sposta_su_schermo,
                    args=(titolo_finestra, schermo_target),
                    daemon=True
                ).start()
            else:
                parla(f"Apro {app_lanciata}.")
            return True

    # --- ORA, DATA E METEO ---
    if any(p in comando for p in ["che ore sono", "che giorno è", "data", "ora"]):
        now = datetime.datetime.now()
        parla(f"Sono le {now.strftime('%H:%M')}.")
        return True

    if any(p in comando for p in ["meteo", "tempo fa", "gradi", "temperatura"]):
        parla("Controllo il meteo.")
        try:
            url = "https://api.open-meteo.com/v1/forecast?latitude=45.73&longitude=9.13&current_weather=true"
            data = json.loads(urllib.request.urlopen(url).read().decode('utf-8'))
            temp = round(data["current_weather"]["temperature"])
            parla(f"A Cantù ci sono {temp} gradi.")
        except Exception:
            parla("Non riesco a recuperare il meteo al momento.")
        return True

    # --- BLOCCO / SPEGNIMENTO PC ---
    if "blocca il pc" in comando or "blocca il computer" in comando or "blocca schermo" in comando:
        parla("Blocco il computer.")
        sistema_schermi.blocca_pc()
        return True

    if "spegni il computer" in comando or "spegni il pc" in comando:
        parla("Arresto del sistema in corso.")
        subprocess.Popen("shutdown /s /t 5", shell=True)
        return True

    if "riavvia il computer" in comando or "riavvia il pc" in comando:
        parla("Riavvio del sistema in corso.")
        subprocess.Popen("shutdown /r /t 5", shell=True)
        return True

    return False

# ==========================================
# CICLO PRINCIPALE
# ==========================================
def avvia_assistente():
    scrivi_log("=== AVVIO SCARLET ===")
    sistema_schermi.avvia_listener_sblocco(parla)
    parla("Scarlet online e operativo.")
    
    while True:
        frase = ascolta()
        if not frase:
            continue
            
        wake_word_trovata = None
        for ww in WAKE_WORDS:
            if ww in frase:
                wake_word_trovata = ww
                break
                
        if not wake_word_trovata:
            continue

        comando = frase.replace(wake_word_trovata, "", 1).strip()

        if not comando:
            parla("Ti ascolto.")
            comando = ascolta()
            if not comando:
                continue

        if any(p in comando for p in ["esci", "stop", "chiuditi", "arrivederci"]):
            parla("Disattivazione in corso. A presto Marco.")
            break

        eseguito = gestisci_comandi_locali(comando)
        if not eseguito:
            parla(f"Non ho ancora un comando per: {comando}")

if __name__ == "__main__":
    avvia_assistente()