import datetime
import glob
import json
import os
import struct
import sys
import threading
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

# Importa i tuoi moduli esistenti
import assistente
import ai_relazioni
import audio_media
import sistema_schermi

if getattr(sys, "frozen", False):
    CARTELLA_BASE = os.path.dirname(sys.executable)
else:
    CARTELLA_BASE = os.path.dirname(os.path.abspath(__file__))

CARTELLA_WEB = os.path.join(CARTELLA_BASE, "web_app")
CARTELLA_SFONDI = os.path.join(CARTELLA_WEB, "sfondi_salvati")
CARTELLA_WE_CACHE = os.path.join(CARTELLA_WEB, "we_cache")
FILE_ARCHIVIO = os.path.join(CARTELLA_BASE, "archivio_scarlet.json")
CARTELLA_DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")

app = Flask(__name__, static_folder=CARTELLA_WEB)
CORS(app)

os.makedirs(CARTELLA_WEB, exist_ok=True)
os.makedirs(CARTELLA_SFONDI, exist_ok=True)
os.makedirs(CARTELLA_WE_CACHE, exist_ok=True)


def carica_archivio():
    if not os.path.exists(FILE_ARCHIVIO):
        dati_iniziali = {"progetti": [], "relazioni": []}
        with open(FILE_ARCHIVIO, "w", encoding="utf-8") as f:
            json.dump(dati_iniziali, f, indent=2, ensure_ascii=False)
        return dati_iniziali
    with open(FILE_ARCHIVIO, "r", encoding="utf-8") as f:
        return json.load(f)


def salva_archivio(dati):
    with open(FILE_ARCHIVIO, "w", encoding="utf-8") as f:
        json.dump(dati, f, indent=2, ensure_ascii=False)


# --- ROTTE INTERFACCIA WEB ---
@app.route("/")
def index():
    return send_from_directory(CARTELLA_WEB, "index.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(CARTELLA_WEB, path)


# --- API UPLOAD SFONDI LOCALI IN QUALITA' ORIGINALE ---
@app.route("/api/upload_sfondo", methods=["POST"])
def upload_sfondo():
    if "file" not in request.files:
        return jsonify({"ok": False, "errore": "Nessun file ricevuto."})
    file = request.files["file"]
    if not file.filename:
        return jsonify({"ok": False, "errore": "Nome file non valido."})

    estensione = os.path.splitext(file.filename)[1].lower()
    nome_sicuro = f"bg_{int(datetime.datetime.now().timestamp())}{estensione}"
    percorso_dest = os.path.join(CARTELLA_SFONDI, nome_sicuro)
    file.save(percorso_dest)

    tipo = "video" if estensione in (".mp4", ".webm", ".mkv", ".mov") else "image"
    url_finale = f"/sfondi_salvati/{nome_sicuro}"
    return jsonify({
        "ok": True,
        "item": {
            "tipo": tipo,
            "url": url_finale,
            "thumb": url_finale if tipo == "image" else "https://cdn-icons-png.flaticon.com/512/1179/1179120.png",
            "titolo": file.filename
        }
    })


# --- API COMANDI SCARLET ---
@app.route("/api/comando", methods=["POST"])
def esegui_comando():
    data = request.json or {}
    testo = data.get("comando", "").lower().strip()
    if not testo:
        return jsonify({"ok": False, "risposta": "Comando vuoto."})

    eseguito = assistente.gestisci_comandi_locali(testo)
    if eseguito:
        return jsonify({"ok": True, "risposta": f"Comando eseguito: {testo}"})
    return jsonify({"ok": False, "risposta": f"Comando non riconosciuto: {testo}"})


@app.route("/api/genera_relazione", methods=["POST"])
def api_relazione():
    data = request.json or {}
    materia = data.get("materia", "").strip()
    argomento = data.get("argomento", "").strip()
    richiesta = f"di {materia} su {argomento}" if materia else f"su {argomento}"

    esito = ai_relazioni.genera_relazione(richiesta)

    archivio = carica_archivio()
    archivio["relazioni"].insert(0, {
        "id": int(datetime.datetime.now().timestamp()),
        "titolo": argomento.capitalize(),
        "materia": materia.upper() if materia else "GENERALE",
        "data": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
        "percorso": f"Desktop/Relazione_{richiesta.replace(' ', '_')}.docx"
    })
    salva_archivio(archivio)

    return jsonify({"ok": True, "messaggio": esito})


# --- API ARCHIVIO PROGETTI E RELAZIONI ---
@app.route("/api/archivio", methods=["GET"])
def get_archivio():
    archivio = carica_archivio()
    files_desktop = glob.glob(os.path.join(CARTELLA_DESKTOP, "Relazione_*.docx"))
    nomi_registrati = {r.get("percorso", "") for r in archivio["relazioni"]}
    for f_path in files_desktop:
        nome_f = os.path.basename(f_path)
        rel_path = f"Desktop/{nome_f}"
        if rel_path not in nomi_registrati:
            archivio["relazioni"].append({
                "id": int(os.path.getmtime(f_path)),
                "titolo": nome_f.replace("Relazione_", "").replace(".docx", "").replace("_", " "),
                "materia": "DOCX",
                "data": datetime.datetime.fromtimestamp(os.path.getmtime(f_path)).strftime("%d/%m/%Y"),
                "percorso": rel_path
            })
    return jsonify(archivio)


@app.route("/api/progetti", methods=["POST"])
def aggiungi_progetto():
    data = request.json or {}
    archivio = carica_archivio()
    nuovo = {
        "id": int(datetime.datetime.now().timestamp()),
        "nome": data.get("nome", "Nuovo Progetto"),
        "categoria": data.get("categoria", "Elettronica / Software"),
        "stato": data.get("stato", "In corso"),
        "note": data.get("note", ""),
        "data": datetime.datetime.now().strftime("%d/%m/%Y")
    }
    archivio["progetti"].insert(0, nuovo)
    salva_archivio(archivio)
    return jsonify({"ok": True, "progetto": nuovo})


@app.route("/api/progetti/<int:proj_id>", methods=["DELETE"])
def elimina_progetto(proj_id):
    archivio = carica_archivio()
    archivio["progetti"] = [p for p in archivio["progetti"] if p["id"] != proj_id]
    salva_archivio(archivio)
    return jsonify({"ok": True})


# --- ESTRATTORE .PKG DI WALLPAPER ENGINE (ESTRAZIONE ASSET HD INTERNI) ---
def estrai_asset_da_pkg(pkg_path, item_id):
    """Legge il formato binario PKGV di Wallpaper Engine ed estrae immagine/video HD principale."""
    # Controlla se già estratto in cache
    for ext in (".mp4", ".webm", ".png", ".jpg", ".jpeg", ".webp"):
        cached = os.path.join(CARTELLA_WE_CACHE, f"{item_id}{ext}")
        if os.path.isfile(cached):
            tipo = "video" if ext in (".mp4", ".webm") else "image"
            return f"/we_cache/{item_id}{ext}", tipo, True

    try:
        with open(pkg_path, "rb") as f:
            magic_len = struct.unpack("<I", f.read(4))[0]
            magic = f.read(magic_len).decode("utf-8", errors="ignore")
            if not magic.startswith("PKGV"):
                return None, None, False

            num_entries = struct.unpack("<I", f.read(4))[0]
            entries = []
            for _ in range(num_entries):
                name_len = struct.unpack("<I", f.read(4))[0]
                name = f.read(name_len).decode("utf-8", errors="ignore")
                offset, size = struct.unpack("<II", f.read(8))
                entries.append((name, offset, size))

            data_start = f.tell()

            # 1. Cerca prima video o immagini dirette dentro il .pkg
            miglior_entry = None
            miglior_ext = None
            max_size = 0
            for name, offset, size in entries:
                low = name.lower()
                for ext in (".mp4", ".webm", ".png", ".jpg", ".jpeg", ".webp"):
                    if low.endswith(ext) and size > max_size:
                        max_size = size
                        miglior_entry = (name, offset, size)
                        miglior_ext = ext

            if miglior_entry and max_size > 50_000:
                _, offset, size = miglior_entry
                f.seek(data_start + offset)
                raw_bytes = f.read(size)
                out_path = os.path.join(CARTELLA_WE_CACHE, f"{item_id}{miglior_ext}")
                with open(out_path, "wb") as out:
                    out.write(raw_bytes)
                tipo = "video" if miglior_ext in (".mp4", ".webm") else "image"
                return f"/we_cache/{item_id}{miglior_ext}", tipo, True

            # 2. Cerca file texture .tex più grande (contiene spesso PNG/JPG incapsulato)
            tex_entries = [(n, o, s) for (n, o, s) in entries if n.lower().endswith(".tex")]
            tex_entries.sort(key=lambda x: x[2], reverse=True)
            for name, offset, size in tex_entries[:3]:
                f.seek(data_start + offset)
                tex_bytes = f.read(size)
                # Cerca firma PNG (\x89PNG) o JPEG (\xff\xd8\xff) dentro il .tex
                png_idx = tex_bytes.find(b"\x89PNG\r\n\x1a\n")
                if png_idx != -1:
                    out_path = os.path.join(CARTELLA_WE_CACHE, f"{item_id}.png")
                    with open(out_path, "wb") as out:
                        out.write(tex_bytes[png_idx:])
                    return f"/we_cache/{item_id}.png", "image", True

                jpg_idx = tex_bytes.find(b"\xff\xd8\xff")
                if jpg_idx != -1:
                    out_path = os.path.join(CARTELLA_WE_CACHE, f"{item_id}.jpg")
                    with open(out_path, "wb") as out:
                        out.write(tex_bytes[jpg_idx:])
                    return f"/we_cache/{item_id}.jpg", "image", True
    except Exception:
        pass

    return None, None, False


def trova_cartella_wallpaper_engine():
    possibili_percorsi = [
        r"C:\Program Files (x86)\Steam\steamapps\workshop\content\431960",
        r"C:\Program Files\Steam\steamapps\workshop\content\431960",
        r"D:\SteamLibrary\steamapps\workshop\content\431960",
        r"E:\SteamLibrary\steamapps\workshop\content\431960",
    ]
    return next((p for p in possibili_percorsi if os.path.exists(p)), None)


def cerca_media_alta_risoluzione(item_dir, item_id, file_rel, preview_rel):
    ext_video = (".mp4", ".webm", ".mkv", ".mov")
    ext_img = (".jpg", ".jpeg", ".png", ".webp")

    # 1. File principale diretto
    file_path = os.path.join(item_dir, file_rel)
    if os.path.isfile(file_path):
        low = file_rel.lower()
        if low.endswith(ext_video):
            return f"/api/we_file/{item_id}/{file_rel.replace(os.sep, '/')}", "video", True
        if low.endswith(ext_img):
            return f"/api/we_file/{item_id}/{file_rel.replace(os.sep, '/')}", "image", True

    # 2. File video/immagine più grande nella cartella (escludendo preview.*)
    miglior_video = None
    max_vid_size = 0
    miglior_img = None
    max_img_size = 0
    pkg_file = None

    for root, _, files in os.walk(item_dir):
        for fname in files:
            low = fname.lower()
            full = os.path.join(root, fname)
            if low.endswith(".pkg"):
                pkg_file = full
            if low.startswith("preview."):
                continue
            rel = os.path.relpath(full, item_dir).replace(os.sep, "/")
            size = os.path.getsize(full)
            if low.endswith(ext_video) and size > max_vid_size:
                max_vid_size = size
                miglior_video = rel
            elif low.endswith(ext_img) and size > max_img_size:
                max_img_size = size
                miglior_img = rel

    if miglior_video:
        return f"/api/we_file/{item_id}/{miglior_video}", "video", True
    if miglior_img and max_img_size > 100_000:
        return f"/api/we_file/{item_id}/{miglior_img}", "image", True

    # 3. Se c'è un file .pkg, estrai l'immagine/video HD contenuto dentro
    if pkg_file:
        url_pkg, tipo_pkg, ok_pkg = estrai_asset_da_pkg(pkg_file, item_id)
        if ok_pkg:
            return url_pkg, tipo_pkg, True

    # 4. Fallback alla preview
    preview_path = os.path.join(item_dir, preview_rel)
    if os.path.isfile(preview_path):
        return f"/api/we_file/{item_id}/{preview_rel.replace(os.sep, '/')}", "image", False

    return None, None, False


@app.route("/api/wallpaper_engine", methods=["GET"])
def lista_wallpaper_engine():
    cartella_we = trova_cartella_wallpaper_engine()
    if not cartella_we:
        return jsonify({"ok": False, "errore": "Cartella Workshop di Wallpaper Engine (431960) non trovata."})

    wallpapers = []
    for item_id in os.listdir(cartella_we):
        item_dir = os.path.join(cartella_we, item_id)
        proj_json = os.path.join(item_dir, "project.json")
        if not os.path.isfile(proj_json):
            continue
        try:
            with open(proj_json, "r", encoding="utf-8", errors="ignore") as f:
                meta = json.load(f)
            titolo = meta.get("title", f"Wallpaper {item_id}")
            file_rel = meta.get("file", "")
            preview_rel = meta.get("preview", "")

            media_url, media_kind, is_hd = cerca_media_alta_risoluzione(item_dir, item_id, file_rel, preview_rel)
            if not media_url:
                continue

            preview_path = os.path.join(item_dir, preview_rel)
            thumb_url = f"/api/we_file/{item_id}/{preview_rel.replace(os.sep, '/')}" if os.path.isfile(preview_path) else media_url

            wallpapers.append({
                "id": item_id,
                "titolo": titolo,
                "tipo": media_kind,
                "hd": is_hd,
                "url": media_url,
                "thumb": thumb_url
            })
        except Exception:
            continue

    wallpapers.sort(key=lambda x: (not x["hd"], x["titolo"].lower()))
    return jsonify({"ok": True, "wallpapers": wallpapers})


@app.route("/api/we_file/<item_id>/<path:filename>")
def servi_file_we(item_id, filename):
    cartella_we = trova_cartella_wallpaper_engine() or ""
    return send_from_directory(os.path.join(cartella_we, item_id), filename)


def avvia_voce_background():
    try:
        assistente.avvia_assistente()
    except Exception as e:
        assistente.scrivi_log(f"Errore thread vocale: {e}")


if __name__ == "__main__":
    threading.Thread(target=avvia_voce_background, daemon=True).start()
    app.run(host="0.0.0.0", port=5000, debug=False)