import os

# Determina il percorso della chiavetta in modo dinamico
base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_path = os.path.join(base_path, "3_Modelli_IA")

# Forza Hugging Face a usare la chiavetta per i modelli pesanti
os.environ['HUGGINGFACE_HUB_CACHE'] = model_path
os.environ['TRANSFORMERS_CACHE'] = model_path

print(f"✅ Configurazione completata!")
print(f"💾 I modelli dell'IA verranno salvati in: {model_path}")