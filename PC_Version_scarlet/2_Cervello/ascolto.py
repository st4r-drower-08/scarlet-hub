import speech_recognition as sr

# Inizializzazione unica per evitare ricalibrazioni continue
recognizer = sr.Recognizer()
recognizer.energy_threshold = 300 
recognizer.dynamic_energy_threshold = False  # Disattiva la calibrazione automatica ad ogni ascolto
recognizer.pause_threshold = 0.3              # Rileva subito quando smetti di parlare (da 0.6s a 0.3s)

def ascolta():
    try:
        with sr.Microphone() as source:
            print("\n⚡ [Orecchio] In ascolto...")
            # Limite massimo di ascolto per frase: 5 secondi
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            
            testo = recognizer.recognize_google(audio, language="it-IT")
            print(f"Hai detto: {testo}")
            return testo
    except Exception:
        return ""