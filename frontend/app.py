"""
Interface Streamlit pour HR-RAG-ASSISTANT - VERSION PERSONNALISÉE
✅ Design unique avec thème violet/vert
✅ Salutations automatiques
✅ Bouton Nouvelle Conversation
✅ Sans sources ni stats inutiles
✅ Message "Backend connecté" masqué (affiché seulement si erreur)
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

# ============================================================================
# CONFIGURATION
# ============================================================================

API_URL = "http://localhost:8000"
HISTORY_DIR = Path("./history")
HISTORY_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="HR-RAG Assistant 🤖",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CSS PERSONNALISÉ - THÈME UNIQUE VIOLET/VERT
# ============================================================================

st.markdown("""
<style>
    /* Thème général - Violet et Vert */
    .main-header {
        font-size: 2.8rem;
        font-weight: 900;
        background: linear-gradient(120deg, #7B1FA2, #4CAF50);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        text-align: center;
        color: #6A1B9A;
        font-size: 1.2rem;
        margin-bottom: 2rem;
        font-weight: 500;
    }
    
    /* Messages utilisateur - Violet */
    .user-message {
        background: linear-gradient(135deg, #E1BEE7 0%, #CE93D8 100%);
        padding: 1.3rem;
        border-radius: 18px;
        border-top-right-radius: 6px;
        margin: 1rem 0;
        margin-left: 15%;
        box-shadow: 0 3px 10px rgba(123, 31, 162, 0.2);
        border-left: 5px solid #7B1FA2;
    }
    
    /* Messages assistant - Vert */
    .assistant-message {
        background: linear-gradient(135deg, #C8E6C9 0%, #A5D6A7 100%);
        padding: 1.3rem;
        border-radius: 18px;
        border-top-left-radius: 6px;
        margin: 1rem 0;
        margin-right: 15%;
        box-shadow: 0 3px 10px rgba(76, 175, 80, 0.2);
        border-left: 5px solid #4CAF50;
    }
    
    /* Notifications */
    .success-notif {
        background: linear-gradient(135deg, #C8E6C9 0%, #A5D6A7 100%);
        padding: 1.2rem;
        border-radius: 10px;
        border-left: 5px solid #4CAF50;
        margin: 1rem 0;
        font-weight: 600;
    }
    
    .error-notif {
        background: linear-gradient(135deg, #FFCDD2 0%, #EF9A9A 100%);
        padding: 1.2rem;
        border-radius: 10px;
        border-left: 5px solid #F44336;
        margin: 1rem 0;
        font-weight: 600;
    }
    
    /* Boutons avec dégradé violet-vert */
    .stButton button {
        background: linear-gradient(135deg, #7B1FA2 0%, #4CAF50 100%);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 700;
        padding: 0.8rem 1.5rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 10px rgba(76, 175, 80, 0.3);
    }
    
    .stButton button:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 15px rgba(123, 31, 162, 0.4);
        background: linear-gradient(135deg, #4CAF50 0%, #7B1FA2 100%);
    }
    
    /* Animations */
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    .fade-in {
        animation: slideIn 0.4s ease;
    }
    
    /* File uploader style */
    .uploadedFile {
        background: linear-gradient(135deg, #F3E5F5 0%, #E1BEE7 100%);
        border-radius: 8px;
        border-left: 4px solid #7B1FA2;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# FONCTIONS API
# ============================================================================

def check_api_health():
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.status_code == 200, response.json()
    except:
        return False, None

def is_greeting(text: str) -> bool:
    """Détecte salutations"""
    greetings = ["bonjour", "salut", "hello", "bonsoir", "hi", "hey", "coucou", "bonne journée"]
    return text.lower().strip() in greetings

def get_greeting_response() -> str:
    """Réponse de salutation"""
    return """👋 **Bonjour !**

Je suis votre assistant RH de **NovaTech**.

Posez-moi vos questions sur :
• 👥 L'équipe dirigeante
• ⏰ Les horaires de travail  
• 🏠 Le télétravail
• 🌴 Les congés
• 📋 Les procédures RH

Je suis là pour vous aider ! 😊"""

def ask_question_api(question: str):
    try:
        response = requests.post(
            f"{API_URL}/ask",
            json={"question": question},
            timeout=120
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("error") and data["error"] != None:
                return {"error": data["error"]}
            return data
        else:
            return {"error": f"Erreur HTTP {response.status_code}"}
            
    except requests.exceptions.Timeout:
        return {"error": "Délai d'attente dépassé (>120s)"}
    except requests.exceptions.ConnectionError:
        return {"error": "Backend déconnecté"}
    except Exception as e:
        return {"error": f"Erreur: {str(e)}"}

def get_stats_api():
    try:
        response = requests.get(f"{API_URL}/stats", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def upload_and_index_api(files):
    try:
        files_data = []
        for uploaded_file in files:
            files_data.append(
                ("files", (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type))
            )
        
        response = requests.post(
            f"{API_URL}/upload",
            files=files_data,
            params={"auto_index": True},
            timeout=120
        )
        
        if response.status_code == 200:
            result = response.json()
            return result.get("indexed", False), result
        else:
            return False, {"error": f"Erreur {response.status_code}"}
            
    except Exception as e:
        return False, {"error": str(e)}

# ============================================================================
# GESTION HISTORIQUE
# ============================================================================

class HistoryManager:
    @staticmethod
    def save_conversation(messages: List[Dict], metadata: Dict = None):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"conversation_{timestamp}.json"
        filepath = HISTORY_DIR / filename
        
        conversation = {
            "timestamp": datetime.now().isoformat(),
            "messages": messages,
            "metadata": metadata or {}
        }
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(conversation, f, ensure_ascii=False, indent=2)
        
        return filepath
    
    @staticmethod
    def load_conversations():
        conversations = []
        for file in sorted(HISTORY_DIR.glob("*.json"), reverse=True):
            try:
                with open(file, "r", encoding="utf-8") as f:
                    conv = json.load(f)
                    conv["filepath"] = str(file)
                    conversations.append(conv)
            except:
                pass
        return conversations
    
    @staticmethod
    def delete_conversation(filepath: str):
        try:
            Path(filepath).unlink()
            return True
        except:
            return False

# ============================================================================
# SESSION STATE
# ============================================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

if "api_connected" not in st.session_state:
    st.session_state.api_connected = False

# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <div style="font-size: 3.5rem;">🤖</div>
        <h2 style="color: #7B1FA2; font-weight: 800;">HR-RAG Assistant</h2>
        <p style="color: #4CAF50; font-size: 1rem; font-weight: 600;">NovaTech RH</p>
    </div>
    """, unsafe_allow_html=True)
    
    # ✅ BOUTON NOUVELLE CONVERSATION
    if st.button("🆕 Nouvelle Conversation", type="primary", use_container_width=True):
        if st.session_state.messages:
            HistoryManager.save_conversation(st.session_state.messages)
            st.success("✅ Conversation sauvegardée")
            time.sleep(0.5)
        st.session_state.messages = []
        st.session_state.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        st.rerun()
    
    # ✅ CORRECTION : Afficher UNIQUEMENT si backend DÉCONNECTÉ
    is_connected, health_data = check_api_health()
    
    if is_connected:
        # Backend connecté : NE RIEN AFFICHER
        st.session_state.api_connected = True
    else:
        # Backend déconnecté : AFFICHER ERREUR
        st.markdown("""
        <div class="error-notif">
            ❌ Backend déconnecté<br>
            <small>Lancez: python main.py</small>
        </div>
        """, unsafe_allow_html=True)
        st.session_state.api_connected = False
    
    st.markdown("---")
    
    # Onglets
    tab1, tab2, tab3 = st.tabs(["📁 Fichiers", "💾 Historique", "⚙️ Options"])
    
    # ========== TAB 1 : FICHIERS ==========
    with tab1:
        st.markdown("### 📤 Ajouter des Documents")
        
        uploaded_files = st.file_uploader(
            "Sélectionnez vos fichiers",
            type=["pdf", "docx", "txt", "md"],
            accept_multiple_files=True,
            help="Formats : PDF, DOCX, TXT, MD"
        )
        
        if uploaded_files:
            st.info(f"📄 {len(uploaded_files)} fichier(s) sélectionné(s)")
            
            if st.button("🚀 Upload et Indexer", type="primary", use_container_width=True):
                with st.spinner("Indexation en cours..."):
                    success, result = upload_and_index_api(uploaded_files)
                    
                    if success:
                        st.success(f"✅ {result.get('files_uploaded', 0)} fichier(s) indexé(s)")
                        time.sleep(2)
                        st.rerun()
                    else:
                        st.error(f"❌ {result.get('message', 'Échec')}")
        
        # ✅ FICHIERS SOURCES (gardé)
        stats = get_stats_api()
        if stats:
            sources = stats.get("sources", [])
            if sources:
                st.markdown("---")
                st.markdown("**📂 Fichiers sources :**")
                for src in sources[:5]:
                    st.markdown(f"• `{src}`")
    
    # ========== TAB 2 : HISTORIQUE ==========
    with tab2:
        st.markdown("### 💾 Historique")
        
        conversations = HistoryManager.load_conversations()
        
        if conversations:
            st.info(f"📊 {len(conversations)} conversation(s)")
            
            for i, conv in enumerate(conversations[:10]):
                timestamp = datetime.fromisoformat(conv["timestamp"])
                date_str = timestamp.strftime("%d/%m/%Y %H:%M")
                num_msgs = len([m for m in conv["messages"] if m["role"] == "user"])
                
                with st.expander(f"🗣️ {date_str} ({num_msgs} questions)"):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        if st.button("📥 Charger", key=f"load_{i}", use_container_width=True):
                            st.session_state.messages = conv["messages"]
                            st.success("✅ Conversation chargée")
                            time.sleep(1)
                            st.rerun()
                    
                    with col2:
                        if st.button("🗑️", key=f"del_{i}"):
                            if HistoryManager.delete_conversation(conv["filepath"]):
                                st.success("✅ Supprimée")
                                time.sleep(1)
                                st.rerun()
                    
                    st.markdown("**Aperçu :**")
                    for msg in conv["messages"][:3]:
                        role = "👤" if msg["role"] == "user" else "🤖"
                        st.caption(f"{role} {msg['content'][:80]}...")
        else:
            st.info("📭 Aucune conversation sauvegardée")
        
        st.markdown("---")
        
        if st.session_state.messages:
            if st.button("💾 Sauvegarder Actuelle", type="primary", use_container_width=True):
                filepath = HistoryManager.save_conversation(st.session_state.messages)
                st.success(f"✅ Sauvegardée")
    
    # ========== TAB 3 : OPTIONS ==========
    with tab3:
        st.markdown("### ⚙️ Options")
        
        if st.button("🔄 Rafraîchir", use_container_width=True):
            st.rerun()
        
        if st.button("🗑️ Effacer Conversation", type="secondary", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        
        st.markdown("---")
        
        st.markdown("### ℹ️ À propos")
        st.caption("HR-RAG Assistant v2.0")
        st.caption("NovaTech France SAS")
        st.caption(f"Session : {st.session_state.session_id}")

# ============================================================================
# ZONE PRINCIPALE
# ============================================================================

# En-tête
st.markdown("<h1 class='main-header'>🤖 HR-RAG Assistant</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Votre assistant RH intelligent de NovaTech</p>", unsafe_allow_html=True)

# Vérification connexion
if not st.session_state.api_connected:
    st.markdown("""
    <div class="error-notif">
        <h3>❌ Backend non disponible</h3>
        <p>Démarrez le serveur backend :</p>
        <code>cd backend && python main.py</code>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Conversation
st.markdown("---")
st.markdown("### 💬 Conversation")

# Afficher messages (SANS SOURCES)
for message in st.session_state.messages:
    if message["role"] == "user":
        with st.chat_message("user", avatar="👤"):
            st.markdown(message["content"])
    else:
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(message["content"])
            
            # ✅ TEMPS SEULEMENT (pas de sources, confiance, chunks)
            if "time_taken" in message and message["time_taken"] > 0:
                st.caption(f"⏱️ {message['time_taken']:.1f}s")

# Zone d'input
st.markdown("---")

col1, col2 = st.columns([6, 1])

with col1:
    question = st.chat_input("💡 Posez votre question RH...")

with col2:
    st.markdown("###")
    # ✅ BOUTON ROUGE FONCTIONNEL
    if st.button("🚀", type="primary", use_container_width=True, key="send_btn"):
        # Trigger l'envoi de la question
        if "temp_question" in st.session_state and st.session_state.temp_question:
            question = st.session_state.temp_question
            st.session_state.temp_question = ""

# Stocker temporairement la question pour le bouton
if question:
    st.session_state.temp_question = question

# Traitement
if question:
    # Ajouter message utilisateur
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })
    
    # ✅ SALUTATIONS
    if is_greeting(question):
        st.session_state.messages.append({
            "role": "assistant",
            "content": get_greeting_response(),
            "time_taken": 0
        })
        st.rerun()
    
    # Question normale
    with st.spinner("🤔 Recherche en cours..."):
        result = ask_question_api(question)
    
    if "error" in result and result["error"]:
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"❌ {result['error']}",
            "time_taken": 0
        })
    else:
        answer = result.get("answer", "Pas de réponse")
        
        if answer:
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "time_taken": result.get("time_taken", 0)
            })
    
    st.rerun()

# Footer
st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    st.caption(f"🆔 {st.session_state.session_id}")

with col2:
    if st.session_state.api_connected:
        st.caption("✅ Connecté")
    else:
        st.caption("❌ Déconnecté")