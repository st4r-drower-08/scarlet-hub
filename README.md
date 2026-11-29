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
Tocca il menu del browser (`⋮` in alto a destra su Android oppure l'icona Condividi su iOS).
Seleziona Aggiungi a schermata Home (o Installa app).
Conferma il nome e avvia Scarlet Hub a schermo intero come una normale app.
💻 Come usarla come Nuova Scheda su PC
Apri https://st4r-drower-08.github.io/scarlet-hub/ sul tuo browser.
Puoi installarla su desktop cliccando sull'icona di installazione nella barra degli indirizzi in alto a destra, oppure impostarla come pagina iniziale del browser.
---
Parte 2: 🖥️ Versione Completa PC (Cervello Python & Comandi Locali)
Per motivi di spazio e limiti di GitHub, nel repository sono caricati solo i file sorgente essenziali all'interno della cartella `PC_Version_scarlet`. Segui questi passaggi nell'ordine indicato per configurare tutto su Windows.
Passo 1: Scarica il progetto e installa Python
In questa pagina GitHub clicca sul pulsante verde `<> Code` → `Download ZIP` ed estrai la cartella sul tuo PC.
Scarica e installa Python 3.10 o superiore dal sito ufficiale: python.org/downloads.
> ⚠️ **IMPORTANTE:** Durante l'installazione spunta obbligatoriamente la casella **"Add python.exe to PATH"** prima di cliccare su *Install Now*.
Passo 2: Crea le cartelle aggiuntive mancanti
All'interno della cartella estratta `PC_Version_scarlet`, crea manualmente le seguenti cartelle vuote (alcune vengono anche generate al primo avvio, ma crearle prima evita errori di percorso):
```text
PC_Version_scarlet/
├── 1_Software/                  <-- (Opzionale) Per tuoi installer o utility extra
├── 2_Cervello/                  <-- Già presente nel repository
│   └── web_app/
│       └── we_cache/            <-- CREA QUESTA: cache per le anteprime degli sfondi
├── 3_Memoria_Robot/             <-- Già presente nel repository
└── 4_Modelli_IA/                <-- CREA QUESTA: se usi modelli vocali/IA offline locali
```
`2_Cervello/web_app/we_cache`: serve per salvare localmente le anteprime degli sfondi di Wallpaper Engine.
`4_Modelli_IA`: se utilizzi modelli vocali offline (es. Vosk o Whisper locali), inserisci qui i file modello scaricati separatamente.
Passo 3: Inserisci la tua chiave API (per le funzioni IA)
Entra nella cartella `PC_Version_scarlet\2_Cervello`.
Apri con il Blocco Note (o VS Code) i file `configura_ia.py` e `ai_relazioni.py`.
Sostituisci `"INSERISCI_LA_TUA_API_KEY"` con la tua chiave API personale e salva entrambi i file.
Passo 4: Installa le librerie Python necessarie
Apri il Prompt dei comandi (`cmd`) dentro la cartella `PC_Version_scarlet\2_Cervello` (scrivi `cmd` nella barra dell'indirizzo della cartella e premi Invio) ed esegui:
```bash
pip install flask flask-cors SpeechRecognition pyttsx3 pyaudio pyautogui pygetwindow python-docx google-genai requests
```
(Nota: se `pyaudio` dovesse dare errore su Windows, installalo con `pip install pipwin` seguito da `pipwin install pyaudio`.)
---
Parte 3: 🚀 Avvio e Creazione di `Scarlet.exe`
Modalità A — Avvio diretto con Python
Dal terminale aperto in `PC_Version_scarlet\2_Cervello`, avvia:
```bash
python server_scarlet.py
```
In alternativa, puoi fare doppio clic su `avvia_robot.vbs` o `avvia_background.vbs` nella stessa cartella per avviare Scarlet in background senza finestra nera del terminale.
Modalità B — Generare l'eseguibile autonomo `Scarlet.exe`
Se desideri compilare l'eseguibile `.exe` per avviare tutto con un clic:
Installa PyInstaller:
```bash
   pip install pyinstaller
   ```
Dalla cartella `2_Cervello`, esegui il comando di compilazione:
```bash
   pyinstaller --onefile --noconsole --name "Scarlet" --add-data "web_app;web_app" --add-data "modelli_relazioni;modelli_relazioni" server_scarlet.py
   ```
Troverai `Scarlet.exe` pronto all'uso dentro la nuova cartella `dist\`.
---
📂 Struttura dei File Principali (`2_Cervello`)
`server_scarlet.py` — Server principale e ponte tra interfaccia web e comandi Windows.
`assistente.py` / `ascolto.py` / `intelligenza.py` — Riconoscimento vocale, voce di risposta e logica dei comandi.
`ai_relazioni.py` / `configura_ia.py` — Generazione automatica di relazioni in formato Word (`.docx`) tramite i modelli in `modelli_relazioni/`.
`audio_media.py` / `sistema_schermi.py` — Controllo volume, microfono, media e gestione finestre multi-monitor.
