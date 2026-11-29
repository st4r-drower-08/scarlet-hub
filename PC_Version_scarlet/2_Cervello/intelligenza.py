import warnings
import os
import requests
warnings.filterwarnings("ignore")
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' 

from transformers import pipeline

BASE_MEMORIA = "D:/PROGETTO_ROBOT/4_Memoria_Robot"
IDENTITA_PATH = os.path.join(BASE_MEMORIA, "identita.txt")
generatore = None

def carica_modello():
    global generatore
    try:
        generatore = pipeline("text-generation", model="gpt2")
        print("✅ Cervello sociale pronto.")
    except Exception as e:
        print(f"⚠️ Errore IA: {e}")

def ottieni_meteo(citta="Verona"):
    try:
        res = requests.get(f"https://wttr.in/{citta}?format=%C+%t")
        return f"A {citta} il tempo è {res.text}" if res.status_code == 200 else "Meteo non disponibile."
    except: return "Errore connessione meteo."

def chiedi_all_ia(domanda):
    domanda_min = domanda.lower()
    if os.path.exists(IDENTITA_PATH):
        with open(IDENTITA_PATH, "r", encoding="utf-8") as f:
            for riga in f:
                riga_min = riga.lower()
                parole = ["chi", "creatore", "squadra", "nato", "marco", "anni", "hobby"]
                if any(p in domanda_min for p in parole) and any(p in riga_min for p in parole):
                    return riga.strip().capitalize()

    if generatore:
        res = generatore(domanda, max_new_tokens=20, pad_token_id=50256, truncation=True)
        return res[0]['generated_text'].replace(domanda, "").strip()
    return "Non so cosa rispondere."