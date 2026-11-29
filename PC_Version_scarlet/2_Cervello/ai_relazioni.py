import datetime
import glob
import os
import re
from docx import Document
from google import genai
import configura_ia

CARTELLA_BASE = os.path.dirname(os.path.abspath(__file__))
CARTELLA_MODELLI = os.path.join(CARTELLA_BASE, "modelli_relazioni")
CARTELLA_OUTPUT = os.path.join(os.path.expanduser("~"), "Desktop")

os.makedirs(CARTELLA_MODELLI, exist_ok=True)


def estrai_testo_completo_docx(percorso_docx):
    """Legge sia i paragrafi sia le tabelle (es. intestazione classe/alunno/data) del modello .docx."""
    doc = Document(percorso_docx)
    righe = []

    for p in doc.paragraphs:
        if p.text.strip():
            righe.append(p.text.strip())

    for table in doc.tables:
        for row in table.rows:
            celle = [c.text.strip().replace("\n", " ") for c in row.cells]
            righe.append(" | ".join(celle))

    return "\n".join(righe)


def trova_modello_pertinente(richiesta):
    """
    Cerca nella cartella modelli_relazioni un file .docx il cui nome
    corrisponda a una parola chiave della richiesta vocale (es. 'elettronica', 'sistemi', 'tpse').
    """
    file_trovati = glob.glob(os.path.join(CARTELLA_MODELLI, "*.docx"))
    if not file_trovati:
        return None, ""

    parole_ignorate = {
        "relazione", "sulla", "sulle", "sullo", "sugli",
        "della", "delle", "dello", "degli", "corso", "prepara", "scrivi"
    }
    parole_richiesta = [
        p for p in re.findall(r'\w+', richiesta.lower())
        if len(p) >= 3 and p not in parole_ignorate
    ]
    richiesta_compatta = re.sub(r'\s+', '', richiesta.lower())

    modello_scelto = None

    # 1. Cerca corrispondenza tra le parole della richiesta (o la frase compatta) e il nome del file .docx
    for percorso in file_trovati:
        nome_senza_est = os.path.splitext(os.path.basename(percorso))[0].lower()
        if nome_senza_est in richiesta_compatta:
            modello_scelto = percorso
            break
        for parola in parole_richiesta:
            if parola in nome_senza_est or nome_senza_est in parola:
                modello_scelto = percorso
                break
        if modello_scelto:
            break

    # 2. Fallback se esiste un modello generale
    if not modello_scelto:
        for percorso in file_trovati:
            nome_senza_est = os.path.splitext(os.path.basename(percorso))[0].lower()
            if nome_senza_est in ["generale", "base", "default", "modello"]:
                modello_scelto = percorso
                break

    # 3. Se c'è un solo file nella cartella, usa quello
    if not modello_scelto and len(file_trovati) == 1:
        modello_scelto = file_trovati[0]

    if not modello_scelto:
        return None, ""

    try:
        contenuto = estrai_testo_completo_docx(modello_scelto)
        nome_file = os.path.basename(modello_scelto)
        return nome_file, contenuto[:4500]
    except Exception:
        return None, ""


def genera_relazione(richiesta):
    """Genera una relazione in formato .docx seguendo il modello della materia e la salva sul Desktop."""
    nome_modello, testo_modello = trova_modello_pertinente(richiesta)
    data_oggi = datetime.datetime.now().strftime("%d/%m/%Y")

    if testo_modello:
        istruzioni_stile = (
            f"Replica fedelmente la struttura, le sezioni numerate, i titoli dei paragrafi, l'intestazione "
            f"(alunno: Marco Stellin, classe: 5tb, data: {data_oggi}) e il registro tecnico del seguente modello "
            f"di riferimento ({nome_modello}):\n\n"
            f"--- INIZIO MODELLO ---\n{testo_modello}\n--- FINE MODELLO ---"
        )
    else:
        istruzioni_stile = (
            f"Intesta il documento a: ISTITUTO ANTONIO SANT'ELIA - Cantù, Alunno: Marco Stellin, Classe: 5tb, Data: {data_oggi}. "
            "Usa una struttura tecnica scolastica chiara con: 1. Obiettivo dell'esperienza, 2. Cenni teorici, "
            "3. Strumentazione e materiali utilizzati, 4. Schema e procedimento operativo, 5. Codice/Analisi dati, 6. Conclusioni."
        )

    prompt = (
        f"Scrivi una relazione tecnica scolastica completa basata su questa richiesta: '{richiesta}'.\n"
        f"{istruzioni_stile}\n\n"
        "Compila tutti i campi al posto dei segnaposto tra parentesi quadre (lasciando solo il segnaposto per eventuali foto/screenshot di circuiti). "
        "Usa '### ' prima dei titoli delle sezioni principali in modo che possano essere formattati correttamente."
    )

    try:
        client = genai.Client(api_key=configura_ia.API_KEY)
        risposta = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        testo_generato = risposta.text

        doc = Document()
        doc.add_heading(f"Relazione - {richiesta.capitalize()}", level=0)

        for riga in testo_generato.splitlines():
            riga_pulita = riga.strip()
            if not riga_pulita:
                continue
            if riga_pulita.startswith("### "):
                doc.add_heading(riga_pulita.replace("### ", ""), level=1)
            elif riga_pulita.startswith("## "):
                doc.add_heading(riga_pulita.replace("## ", ""), level=1)
            else:
                doc.add_paragraph(riga_pulita.replace("**", ""))

        nome_file_out = re.sub(r'[^\w\s-]', '', richiesta).strip().replace(' ', '_')
        percorso_finale = os.path.join(CARTELLA_OUTPUT, f"Relazione_{nome_file_out}.docx")
        doc.save(percorso_finale)

        if nome_modello:
            nome_pulito = os.path.splitext(nome_modello)[0]
            return f"Relazione completata usando il modello di {nome_pulito} e salvata sul Desktop."
        return "Relazione completata e salvata sul Desktop."
    except Exception as e:
        return f"Errore durante la generazione della relazione: {e}"