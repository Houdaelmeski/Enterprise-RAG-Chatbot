"""
Liste tous les modèles Gemini disponibles pour votre clé
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ GOOGLE_API_KEY non trouvée")
    exit(1)

print("="*60)
print("📋 MODÈLES GEMINI DISPONIBLES")
print("="*60)

genai.configure(api_key=api_key)

try:
    models = genai.list_models()
    
    print("\n✅ Modèles trouvés :\n")
    
    for model in models:
        # Filtrer seulement ceux qui supportent generateContent
        if 'generateContent' in model.supported_generation_methods:
            print(f"   ✅ {model.name}")
            print(f"      Description: {model.display_name}")
            print()
    
except Exception as e:
    print(f"❌ Erreur : {e}")