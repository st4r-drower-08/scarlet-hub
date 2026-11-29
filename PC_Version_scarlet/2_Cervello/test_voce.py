import asyncio
import edge_tts
import pygame
import os

# Voce italiana neurale ad alta qualità
VOICE = "it-IT-DiegoNeural"
OUTPUT_FILE = "voce_temp.mp3"

pygame.mixer.init()

async def _genera_audio(testo):
    communicate = edge_tts.Communicate(testo, VOICE)
    await communicate.save(OUTPUT_FILE)

def parla(testo):
    print(f"🤖 Robot: {testo}")
    try:
        asyncio.run(_genera_audio(testo))
        pygame.mixer.music.load(OUTPUT_FILE)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
            
        pygame.mixer.music.unload()
        if os.path.exists(OUTPUT_FILE):
            os.remove(OUTPUT_FILE)
    except Exception as e:
        print(f"⚠️ Errore riproduzione voce: {e}")