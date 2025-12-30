"""
Test rapide de votre clé Gemini
"""

import os
from dotenv import load_dotenv

# Charger .env
load_dotenv()

print("="*60)
print("🧪 TEST DE VOTRE CLÉ GEMINI")
print("="*60)

# Vérifier que la clé existe
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ ERREUR : GOOGLE_API_KEY non trouvée dans .env")
    print("Assurez-vous d'avoir créé le fichier .env avec votre clé")
    exit(1)

print(f"✅ Clé trouvée : {api_key[:20]}...{api_key[-4:]}")

# Tester Gemini
try:
    print("\n📡 Connexion à Gemini...")
    import google.generativeai as genai
    
    genai.configure(api_key=api_key)
    
    # Utiliser le meilleur modèle disponible
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    print(f"   Modèle sélectionné : {model_name}")
    
    model = genai.GenerativeModel(model_name)
    
    print("✅ Connexion établie")
    
    # Test simple
    print("\n🤖 Test de génération...")
    response = model.generate_content("Dis simplement 'Bonjour, je fonctionne correctement !' en français.")
    
    print(f"✅ Réponse reçue :")
    print(f"   {response.text}")
    
    print("\n" + "="*60)
    print("🎉 GEMINI FONCTIONNE PARFAITEMENT !")
    print("="*60)
    print("\n💡 Vous pouvez maintenant :")
    print("   1. Créer les modules src/")
    print("   2. Lancer votre chatbot avec Gemini")
    print("   3. Économiser 4.4 GB d'espace disque (vs Ollama)")
    
except ImportError:
    print("\n❌ ERREUR : Package 'google-generativeai' non installé")
    print("\n📦 Installation nécessaire :")
    print("   pip install google-generativeai")
    
except Exception as e:
    print(f"\n❌ ERREUR : {e}")
    print("\n🔍 Vérifications :")
    print("   1. Votre clé API est-elle correcte ?")
    print("   2. Avez-vous une connexion Internet ?")
    print("   3. La clé est-elle activée sur https://makersuite.google.com ?")