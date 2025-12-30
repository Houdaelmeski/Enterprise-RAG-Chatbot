"""
Module LLM Universel
✅ Ollama (Mistral, Llama) - LOCAL, ILLIMITÉ
✅ Gemini (Google) - CLOUD, quota
✅ Fallback automatique Gemini → Ollama si quota dépassé
✅ Compatible avec le code existant
"""

import os
import time
import logging
import requests
import warnings
from typing import Optional, Dict, Any
from dotenv import load_dotenv

warnings.filterwarnings("ignore")
load_dotenv()

# ------------------------------------------------------------------
# Logging
# ------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("LLM")

# ==================================================================
# GEMINI CLOUD
# ==================================================================

class GeminiCloudLLM:
    """
    Client Google Gemini (Cloud)
    """

    def __init__(self, model_name: Optional[str] = None):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self.model_name = model_name or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.temperature = 0.1
        self.max_tokens = 500

        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY manquante")

        logger.info(f"🤖 Initialisation Gemini: {self.model_name}")
        self._setup()

    def _setup(self):
        import google.generativeai as genai

        genai.configure(api_key=self.api_key)

        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={
                "temperature": self.temperature,
                "max_output_tokens": self.max_tokens
            }
        )

        logger.info("✅ Gemini prêt")

    def generate(self, prompt: str, max_tokens: Optional[int] = None) -> str:
        try:
            start = time.time()
            response = self.model.generate_content(prompt)
            logger.info(f"✅ Gemini réponse en {time.time() - start:.2f}s")

            return response.text.strip() if response.text else "Réponse vide"

        except Exception as e:
            msg = str(e).lower()
            # ✅ CORRECTION : Détection plus robuste du quota
            if any(keyword in msg for keyword in ["quota", "rate", "limit", "resource_exhausted"]):
                logger.warning(f"⚠️ Quota Gemini dépassé : {str(e)[:100]}")
                return "QUOTA_EXCEEDED"
            
            logger.error(f"❌ Erreur Gemini : {str(e)[:100]}")
            return f"GEMINI_ERROR: {str(e)[:100]}"

    def test_connection(self) -> Dict[str, Any]:
        r = self.generate("Réponds OK")
        return {
            "status": "ok" if "error" not in r.lower() and "quota" not in r.lower() else "error",
            "message": r,
            "model": self.model_name
        }

    def get_model_info(self) -> Dict[str, Any]:
        return {
            "provider": "gemini",
            "model": self.model_name,
            "type": "cloud"
        }

    def check_model_available(self) -> bool:
        return self.test_connection()["status"] == "ok"


# Alias pour compatibilité
GeminiLLM_Original = GeminiCloudLLM

# ==================================================================
# OLLAMA LOCAL
# ==================================================================

class OllamaLLM:
    """
    Client Ollama (Local)
    """

    def __init__(self, model_name: Optional[str] = None):
        self.base_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.model_name = model_name or os.getenv("OLLAMA_MODEL", "mistral:latest")
        self.temperature = 0.1
        self.max_tokens = 200

        logger.info(f"🤖 Initialisation Ollama: {self.model_name}")
        self._check_ollama()

    def _check_ollama(self):
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if r.status_code != 200:
                raise Exception("Ollama non disponible")

            models = [m["name"] for m in r.json().get("models", [])]
            logger.info(f"📦 Modèles Ollama: {models}")

            if self.model_name not in models:
                logger.warning(f"⚠️ Modèle {self.model_name} non trouvé")
                logger.info(f"💡 Lance: ollama pull {self.model_name}")

        except Exception:
            raise ConnectionError(
                "❌ Ollama non accessible\n"
                "💡 Lance: ollama serve"
            )

    def generate(self, prompt: str, max_tokens: Optional[int] = None) -> str:
        try:
            start = time.time()
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": self.temperature,
                    "num_predict": max_tokens or self.max_tokens
                }
            }

            r = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=300
            )

            if r.status_code == 200:
                logger.info(f"✅ Ollama réponse en {time.time() - start:.2f}s")
                return r.json().get("response", "").strip()

            return f"OLLAMA_ERROR_HTTP_{r.status_code}"

        except Exception as e:
            return f"OLLAMA_ERROR: {str(e)[:100]}"

    def test_connection(self) -> Dict[str, Any]:
        r = self.generate("Réponds OK")
        return {
            "status": "ok" if "ERROR" not in r else "error",
            "message": r,
            "model": self.model_name
        }

    def get_model_info(self) -> Dict[str, Any]:
        return {
            "provider": "ollama",
            "model": self.model_name,
            "type": "local"
        }

    def check_model_available(self) -> bool:
        return self.test_connection()["status"] == "ok"


# ==================================================================
# WRAPPER UNIVERSEL (CLASSE UTILISÉE PARTOUT)
# ==================================================================

class GeminiLLM:
    """
    LLM universel avec fallback automatique
    Si Gemini atteint le quota → Bascule automatiquement sur Ollama
    """

    def __init__(self, model_name: Optional[str] = None):
        self.provider = os.getenv("LLM_PROVIDER", "ollama").lower()
        self.llm = None
        self.active_provider = None
        self.ollama_fallback = None  # ✅ AJOUT : Instance Ollama de secours
        
        logger.info(f"🔧 LLM_PROVIDER configuré : {self.provider}")

        if self.provider == "ollama":
            try:
                self.llm = OllamaLLM(model_name)
                self.active_provider = "ollama"
                logger.info("✅ LLM actif: Ollama (LOCAL, ILLIMITÉ)")
            except Exception as e:
                logger.warning(f"⚠️ Ollama indisponible: {e}")
                logger.info("🔄 Fallback sur Gemini...")
                self.llm = GeminiLLM_Original(model_name)
                self.active_provider = "gemini"
                logger.info("✅ LLM actif: Gemini (CLOUD, quotas)")

        elif self.provider == "gemini":
            try:
                self.llm = GeminiLLM_Original(model_name)
                self.active_provider = "gemini"
                logger.info("✅ LLM actif: Gemini (CLOUD, quotas)")
                
                # ✅ AJOUT : Préparer Ollama en fallback
                try:
                    self.ollama_fallback = OllamaLLM(model_name)
                    logger.info("🔄 Ollama prêt en fallback si quota Gemini dépassé")
                except Exception as e:
                    logger.warning(f"⚠️ Ollama fallback non disponible: {e}")
                    
            except Exception as e:
                logger.warning(f"⚠️ Gemini indisponible: {e}")
                logger.info("🔄 Fallback sur Ollama...")
                self.llm = OllamaLLM(model_name)
                self.active_provider = "ollama"
                logger.info("✅ LLM actif: Ollama (LOCAL, ILLIMITÉ)")

        else:
            raise ValueError(f"LLM_PROVIDER invalide: {self.provider}")

    def generate(self, prompt: str, max_tokens: Optional[int] = None) -> str:
        """
        Génère une réponse avec fallback automatique
        """
        response = self.llm.generate(prompt, max_tokens)

        # ✅ CORRECTION : Détection et basculement automatique
        if response == "QUOTA_EXCEEDED":
            logger.warning("🚨 Quota Gemini dépassé → Basculement automatique sur Ollama")
            
            # Si fallback déjà préparé
            if self.ollama_fallback:
                logger.info("⚡ Utilisation du fallback Ollama...")
                response = self.ollama_fallback.generate(prompt, max_tokens)
                logger.info("✅ Réponse générée par Ollama (fallback)")
            else:
                # Créer Ollama à la volée
                try:
                    logger.info("⚡ Initialisation Ollama en urgence...")
                    ollama = OllamaLLM()
                    response = ollama.generate(prompt, max_tokens)
                    
                    # Sauvegarder pour les prochaines fois
                    self.ollama_fallback = ollama
                    logger.info("✅ Réponse générée par Ollama (fallback)")
                except Exception as e:
                    logger.error(f"❌ Impossible d'utiliser Ollama en fallback: {e}")
                    response = "Quota Gemini dépassé et Ollama non disponible. Veuillez réessayer plus tard."

        return response

    def test_connection(self) -> Dict[str, Any]:
        info = self.llm.test_connection()
        info["active_provider"] = self.active_provider
        info["has_fallback"] = self.ollama_fallback is not None
        return info

    def get_model_info(self) -> Dict[str, Any]:
        info = self.llm.get_model_info()
        info["active_provider"] = self.active_provider
        info["fallback_available"] = self.ollama_fallback is not None
        return info

    def check_model_available(self) -> bool:
        return self.llm.check_model_available()


# ==================================================================
# TEST LOCAL
# ==================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🧪 TEST LLM AVEC FALLBACK AUTOMATIQUE")
    print("="*60)
    
    llm = GeminiLLM()
    
    print("\n1️⃣ Test de connexion:")
    print(llm.test_connection())
    
    print("\n2️⃣ Test de génération:")
    response = llm.generate("En une phrase, explique ce qu'est le RAG.")
    print(f"Réponse: {response}")
    
    print("\n3️⃣ Informations du modèle:")
    print(llm.get_model_info())
    
    print("\n" + "="*60)