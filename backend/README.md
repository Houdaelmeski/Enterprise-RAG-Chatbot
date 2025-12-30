# Enterprise-RAG-Chatbot
## Développement d'un Agent Conversationnel d'Entreprise avec RAG

Enterprise-RAG-Chatbot est un agent conversationnel intelligent basé sur l’architecture
**Retrieval-Augmented Generation (RAG)**.  
Il permet de répondre de manière contextuelle et précise aux questions des utilisateurs
en s’appuyant sur des documents internes d’entreprise.

---

## 🧠 Architecture du système
- **Backend** : FastAPI  
- **LLM** : Modèle de langage (Gemini / LLM API)  
- **Vector Store** : ChromaDB  
- **Embeddings** : Sentence embeddings  
- **Frontend** : Streamlit  

---

## ✨ Fonctionnalités
- Ingestion et indexation de documents (PDF, TXT)
- Découpage intelligent des textes
- Recherche sémantique via similarité vectorielle
- Génération de réponses enrichies par le contexte
- Gestion de l’historique des conversations
- Architecture modulaire et extensible

---

## 📁 Structure du projet
# 🤖 Enterprise-RAG-Chatbot

## Développement d'un Agent Conversationnel d'Entreprise avec RAG

Enterprise-RAG-Chatbot est un agent conversationnel intelligent basé sur l'architecture **Retrieval-Augmented Generation (RAG)**. Il permet de répondre de manière contextuelle et précise aux questions des utilisateurs en s'appuyant sur des documents internes d'entreprise.

---

## 🧠 Architecture du système

- **Backend** : FastAPI  
- **LLM** : Modèle de langage (Gemini / LLM API)  
- **LLM Principal** : Google Gemini API (modèle par défaut)  
- **LLM** : Mistral (via Ollama) - activé automatiquement en cas d'épuisement du quota API  
- **Vector Store** : ChromaDB  
- **Embeddings** : Sentence embeddings  
- **Frontend** : Streamlit  

---

## ✨ Fonctionnalités

- Ingestion et indexation de documents (PDF, TXT)
- Découpage intelligent des textes
- Recherche sémantique via similarité vectorielle
- Génération de réponses enrichies par le contexte
- Gestion de l'historique des conversations
- Architecture modulaire et extensible

---

## 📁 Structure du projet
```
Enterprise-RAG-Chatbot/
├── backend/
│   ├── src/
│   │   ├── data_processing/
│   │   ├── retrieval/
│   │   ├── generation/
│   │   └── vector_store/
│   ├── main.py
│   ├── ingest.py
│   └── requirements.txt
│
├── frontend/
│   └── app.py
│
└── README.md
```

---

## ⚙️ Installation
```bash
pip install -r backend/requirements.txt
```

---

## 🚀 Lancement du projet

### 1️⃣ Lancer le backend
```bash
cd backend
uvicorn main:app --reload
```

### 2️⃣ Lancer le frontend
```bash
cd frontend
streamlit run app.py
```

---

## 🔐 Configuration

Créer un fichier `.env` dans le dossier `backend` :
```env
API_KEY=your_api_key_here
```

⚠️ Le fichier `.env` n'est pas inclus dans le dépôt pour des raisons de sécurité.

---

## 🎓 Contexte académique

Ce projet a été réalisé dans le cadre d'un **Projet de Fin d'Année (PFA)** et vise à démontrer l'utilisation des LLM et RAG pour la gestion intelligente de l'information en entreprise.

---

## 👩‍💻 Auteur

**Houda Elmeski**  
Étudiante en Génie Informatique - École Marocaine des Sciences de l'Ingénieur

- GitHub : [@Houdaelmeski](https://github.com/Houdaelmeski)
- LinkedIn : Houda El MESKI

---

## 📝 Licence

Ce projet a été développé dans le cadre d'un projet académique (PFA).

---

## 🙏 Remerciements

Merci à mes encadrants et à l'équipe pédagogique de l'EMSI pour leur soutien tout au long de ce projet.

---

**⭐ Si ce projet vous a été utile, n'hésitez pas à lui donner une étoile sur GitHub !**