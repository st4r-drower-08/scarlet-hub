🔴 Scarlet Hub — Guida Completa all'Installazione e all'Uso
Scarlet Hub è un ecosistema personale composto da due versioni pensate per lavorare insieme o separatamente:
🌐 Versione Web App (PC & Smartphone): funziona ovunque senza installare nulla, direttamente dal browser o installata come app sulla schermata Home del telefono.
🖥️ Versione Completa PC (con Cervello Python): trasforma Scarlet in un vero assistente vocale per Windows capace di aprire programmi, gestire più monitor, generare relazioni scolastiche in `.docx` e pescare gli sfondi HD direttamente dalla libreria di Steam Wallpaper Engine.
---
Parte 1: 🌐 Versione Web App (PC, Android, iPhone)
Questa versione non richiede Python né configurazioni tecniche ed è subito pronta all'uso.
🔗 Link diretto: https://st4r-drower-08.github.io/scarlet-hub/
📱 Come installarla come App sul telefono
Apri il link qui sopra dal browser dello smartphone (Chrome su Android o Safari su iPhone).
Tocca il menu del browser (`⋮` in alto a destra su Android oppure l'icona Condividi `□↑` in basso su iOS).
Seleziona Aggiungi a schermata Home (o Installa app).
Conferma il nome e avvia Scarlet Hub a schermo intero come una normale app.
💻 Come usarla come Nuova Scheda su PC
Apri https://st4r-drower-08.github.io/scarlet-hub/ sul tuo browser.
Puoi installarla su desktop cliccando sull'icona di installazione nella barra degli indirizzi in alto a destra, oppure impostarla come pagina iniziale del browser.
---
Parte 2: 🖥️ Versione Completa PC (Cervello Python & Comandi Locali)
Se hai scaricato anche i file sorgente Python (`server_scarlet.py`, `assistente.py`, `ai_relazioni.py`, ecc.), segui questi passaggi per configurare tutto su Windows in pochi minuti.
Passo 1: Installa Python dal Prompt dei comandi (`cmd`)
Premi il tasto Windows, scrivi `cmd`, fai tasto destro su Prompt dei comandi e clicca Esegui come amministratore.
Incolla questo comando e premi Invio per installare Python automaticamente:
```cmd
   winget install -e --id Python.Python.3.12
   ```
Importante: Al termine dell'installazione chiudi e riapri il Prompt dei comandi (`cmd`), altrimenti Windows non riconoscerà i nuovi comandi `python` e `pip`.
Passo 2: Entra nella cartella di Scarlet e installa le librerie
Apri la cartella dove hai salvato i file di Scarlet, copia il percorso dalla barra in alto (es. `C:\Users\TuoNome\Desktop\PROGETTO_ROBOT\2_Cervello`).
Nel `cmd` scrivi `cd ` seguito dal percorso tra virgolette e installa tutte le librerie necessarie:
```cmd
   cd "C:\percorso\della\tua\cartella\2_Cervello"
   pip install flask flask-cors python-docx SpeechRecognition pyaudio pyttsx3 pyautogui screeninfo requests google-genai
   ```
> **Nota per il microfono (`pyaudio`):** Se durante l'installazione `pyaudio` dovesse dare errore, esegui questi due comandi per installarlo senza compilazione:
   > ```cmd
   > pip install pipwin
   > pipwin install pyaudio
   > ```
Passo 3: Configura la Chiave API per le Relazioni AI (Opzionale)
Se utilizzi il modulo `ai_relazioni.py` per generare relazioni scolastiche automatiche in Word (`.docx`):
Ottieni una chiave gratuita su Google AI Studio.
Imposta la variabile d'ambiente su Windows tramite `cmd` (sostituendo `LA_TUA_CHIAVE` con la tua API key):
```cmd
   setx GEMINI_API_KEY "LA_TUA_CHIAVE"
   ```
Riavvia il `cmd` per rendere attiva la chiave.
Passo 4: Avvia Scarlet (oppure crea `Scarlet.exe`)
Hai due modi per avviare il sistema:
Opzione A — Avvio rapido tramite Python:
```cmd
  python server_scarlet.py
  ```
Lascia aperta la finestra e apri il browser su `http://localhost:5000`.
Opzione B — Creazione dell'eseguibile `Scarlet.exe` (Consigliato, senza finestra nera):
```cmd
  pip install pyinstaller
  pyinstaller --noconsole --onefile --exclude-module torch --exclude-module tensorflow --exclude-module scipy --exclude-module transformers --name "Scarlet" server_scarlet.py
  move /Y dist\Scarlet.exe .
  start "" Scarlet.exe
  ```
Attendi circa 10 secondi per l'avvio in background, poi apri `http://localhost:5000`.
(Se vuoi che Scarlet parta da solo all'accensione del PC, premi `Win + R`, scrivi `shell:startup`, premi Invio e metti un collegamento a `Scarlet.exe` dentro quella cartella.)
---
📱 Come collegare il telefono al PC sulla rete Wi-Fi di casa
Se usi la Versione Completa PC e vuoi comandare il computer dal telefono mentre sei connesso allo stesso router:
Imposta la rete del PC su "Privata": su Windows vai su Impostazioni → Rete e Internet → Ethernet (o Wi-Fi) e seleziona Rete privata (se è su Pubblica, il firewall di Windows blocca il telefono).
Apri la porta `5000` nel Firewall (una sola volta): esegui nel `cmd` come amministratore:
```cmd
   netsh advfirewall firewall add rule name="Scarlet Hub 5000" dir=in action=allow protocol=TCP localport=5000
   ```
Trova l'IP del PC: scrivi `ipconfig` nel `cmd` e cerca la riga Indirizzo IPv4 (es. `192.168.1.50`).
Dal browser del telefono apri `http://192.168.1.50:5000` (sostituendo con l'IP del tuo PC).
---
🎨 Guida alle Funzioni dell'Interfaccia
1. Sfondi HD e Animati (Pulsante `+` in basso a destra)
Clicca su `+` → `add media`:
File dal dispositivo: carica immagini (`.jpg`, `.png`, `.webp`, `.gif`) o video (`.mp4`, `.webm`) in risoluzione nativa senza perdita di nitidezza.
Link YouTube: incolla l'URL di qualsiasi video o loop YouTube per riprodurlo a tutto schermo in 1080p.
Link Diretto HD: incolla l'URL diretto di un file immagine o `.mp4` sul web.
Wallpaper Engine (Steam) (solo versione PC): scansiona automaticamente la cartella Workshop di Steam (`431960`) ed estrae sfondi video e immagini in alta definizione.
Gestione griglia sfondi: clicca su una miniatura per applicarla; fai tasto destro (o tieni premuto da smartphone) per far apparire delete ed eliminarla; clicca su reset in alto per tornare allo sfondo scuro base.
2. Pannello Impostazioni (Pulsante Ingranaggio in basso a destra)
DATE & TIME: attiva/disattiva l'orologio, scegli formato 12h o 24h, mostra la data, sposta l'orologio al centro dello schermo e regola opacità e dimensioni.
SEARCHBAR: regola la trasparenza della barra principale e scegli il motore di ricerca (Google, YouTube, GitHub, Wikipedia) o la dettatura vocale.
SHORTCUTS: gestisci le scorciatoie rapide. Clicca + Aggiungi Scorciatoia per inserire nuovi siti ed elimina quelli esistenti con la `✕`.
AUTO THEME: alterna tema dark e light e cambia l'accento cromatico (average o complementary).
MISCELLANEOUS: regola l'opacità dei due pulsanti flottanti in basso a destra.
3. Comandi Vocali & Relazioni Word (solo versione PC)
Comandi rapidi / vocali: puoi chiedere a Scarlet di aprire programmi (es. "Apri Spotify", "Apri Discord sul secondo schermo"), controllare aggiornamenti o bloccare il PC.
Relazioni (.docx): nella scheda Relazioni, seleziona la materia (Sistemi Automatici, Elettronica, TPSE), scrivi l'argomento e clicca Genera Documento Word per salvare automaticamente il file impaginato sul Desktop.
---
🔒 Privacy
Tutte le impostazioni grafiche, gli sfondi salvati, le scorciatoie e gli appunti vengono memorizzati esclusivamente in locale sul tuo dispositivo (`localStorage` e cartella locale del PC).
