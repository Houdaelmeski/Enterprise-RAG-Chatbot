#!/usr/bin/env python3
"""
Point d'entrée principal - API FastAPI pour HR-RAG-ASSISTANT
Version améliorée avec endpoint d'upload de fichiers
"""

import sys
import os
import time
import shutil
from pathlib import Path
from dotenv import load_dotenv

# Charger .env
load_dotenv()

# Configuration du path
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict

# Imports modulaires
from src.retrieval.rag_system import RAGSystem

# ============================================================================
# Configuration de l'API
# ============================================================================

app = FastAPI(
    title="HR-RAG-ASSISTANT API",
    description="Assistant RH intelligent utilisant RAG avec Gemini 2.5",
    version="2.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS - Pour communication avec Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production: ["http://localhost:8501"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration des chemins
DOCUMENTS_DIR = BASE_DIR / "documents"
DOCUMENTS_DIR.mkdir(exist_ok=True)

# ============================================================================
# Modèles Pydantic
# ============================================================================

class QueryRequest(BaseModel):
    question: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "Quelle est la politique de congés?"
            }
        }

class Source(BaseModel):
    document: str
    score: float
    page: Optional[int] = None

class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: List[Source]
    model_used: str
    confidence: float
    time_taken: float
    chunks_found: int
    error: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    chromadb: Dict
    gemini: Dict
    timestamp: float

class StatsResponse(BaseModel):
    total_documents: int
    embedding_model: str
    llm_model: str
    sources: List[str]

class IndexRequest(BaseModel):
    force_reindex: bool = False

class UploadResponse(BaseModel):
    status: str
    message: str
    files_uploaded: int
    files_list: List[str]
    indexed: bool

# ============================================================================
# Initialisation du système RAG
# ============================================================================

rag_system: Optional[RAGSystem] = None

@app.on_event("startup")
async def startup_event():
    """Initialise le système RAG au démarrage"""
    global rag_system
    try:
        print("🚀 Démarrage du système RAG avec Gemini...")
        rag_system = RAGSystem()
        print("✅ Système RAG initialisé avec succès")
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation du RAG: {e}")
        rag_system = None

@app.on_event("shutdown")
async def shutdown_event():
    """Nettoyage à l'arrêt"""
    print("🛑 Arrêt du système RAG...")

# ============================================================================
# Routes de l'API
# ============================================================================

@app.get("/")
def root():
    """Route racine - Informations de l'API"""
    return {
        "service": "HR-RAG-ASSISTANT",
        "version": "2.1.0",
        "status": "online",
        "llm": "Gemini 2.5 Flash",
        "endpoints": {
            "/ask": "POST - Poser une question",
            "/upload": "POST - Upload de fichiers",
            "/health": "GET - Vérifier l'état du système",
            "/stats": "GET - Statistiques de la base",
            "/index": "POST - Indexer les documents",
            "/documents": "GET - Liste des documents",
            "/docs": "GET - Documentation interactive"
        }
    }

@app.post("/ask", response_model=QueryResponse)
async def ask_question(query: QueryRequest):
    """
    Endpoint principal pour poser des questions au système RAG
    """
    if rag_system is None:
        raise HTTPException(status_code=503, detail="Système RAG non initialisé")
    
    start_time = time.time()
    
    try:
        # Appel au système RAG
        result = rag_system.query(query.question)
        
        # Formatage des sources
        sources = [
            Source(
                document=src.get('metadata', {}).get('source', 'Inconnu'),
                score=1 - src.get('distance', 0.0),  # Convertir distance en score
                page=src.get('metadata', {}).get('page')
            )
            for src in result.get('sources', [])
        ]
        
        return QueryResponse(
            question=result['question'],
            answer=result['answer'],
            sources=sources,
            model_used=result.get('model_used', 'gemini-2.5-flash'),
            confidence=result.get('confidence', 0.0),
            time_taken=round(time.time() - start_time, 2),
            chunks_found=len(sources),
            error=None
        )
        
    except Exception as e:
        return QueryResponse(
            question=query.question,
            answer=f"Erreur lors du traitement: {str(e)}",
            sources=[],
            model_used="N/A",
            confidence=0.0,
            time_taken=round(time.time() - start_time, 2),
            chunks_found=0,
            error=str(e)
        )

@app.post("/upload", response_model=UploadResponse)
async def upload_files(
    files: List[UploadFile] = File(...),
    auto_index: bool = True
):
    """
    ✅ NOUVEAU : Endpoint pour upload de fichiers
    
    Args:
        files: Liste de fichiers à uploader
        auto_index: Si True, déclenche l'indexation automatique
        
    Returns:
        Statut de l'upload et indexation
    """
    if not files:
        raise HTTPException(status_code=400, detail="Aucun fichier fourni")
    
    uploaded_files = []
    failed_files = []
    
    # Extensions autorisées
    ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.txt', '.md'}
    
    for file in files:
        try:
            # Vérifier l'extension
            file_ext = Path(file.filename).suffix.lower()
            if file_ext not in ALLOWED_EXTENSIONS:
                failed_files.append(f"{file.filename} (extension non supportée)")
                continue
            
            # Sauvegarder le fichier
            file_path = DOCUMENTS_DIR / file.filename
            
            # Si le fichier existe, ajouter un timestamp
            if file_path.exists():
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                name = file_path.stem
                ext = file_path.suffix
                file_path = DOCUMENTS_DIR / f"{name}_{timestamp}{ext}"
            
            # Écrire le fichier
            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)
            
            uploaded_files.append(file.filename)
            print(f"✅ Fichier sauvegardé : {file_path.name}")
            
        except Exception as e:
            failed_files.append(f"{file.filename} (erreur: {str(e)})")
            print(f"❌ Erreur upload {file.filename}: {e}")
    
    # Indexation automatique si demandée
    indexed = False
    if auto_index and uploaded_files and rag_system:
        try:
            print("🔄 Déclenchement de l'indexation automatique...")
            indexed = rag_system.index_documents(force_reindex=True)
            if indexed:
                print("✅ Indexation réussie")
            else:
                print("⚠️ Indexation échouée")
        except Exception as e:
            print(f"❌ Erreur indexation: {e}")
    
    # Message de réponse
    if failed_files:
        message = f"{len(uploaded_files)} fichier(s) uploadé(s), {len(failed_files)} échoué(s)"
    else:
        message = f"{len(uploaded_files)} fichier(s) uploadé(s) avec succès"
    
    if indexed:
        message += " et indexés"
    
    return UploadResponse(
        status="success" if uploaded_files else "failed",
        message=message,
        files_uploaded=len(uploaded_files),
        files_list=uploaded_files,
        indexed=indexed
    )

@app.get("/documents")
async def list_documents():
    """
    ✅ NOUVEAU : Liste tous les documents dans le dossier
    
    Returns:
        Liste des fichiers avec métadonnées
    """
    try:
        files_info = []
        
        for file_path in DOCUMENTS_DIR.glob("*"):
            if file_path.is_file():
                stat = file_path.stat()
                files_info.append({
                    "name": file_path.name,
                    "size": stat.st_size,
                    "modified": stat.st_mtime,
                    "extension": file_path.suffix
                })
        
        return {
            "total": len(files_info),
            "files": sorted(files_info, key=lambda x: x["modified"], reverse=True)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/documents/{filename}")
async def delete_document(filename: str):
    """
    ✅ NOUVEAU : Supprime un document
    
    Args:
        filename: Nom du fichier à supprimer
        
    Returns:
        Statut de la suppression
    """
    try:
        file_path = DOCUMENTS_DIR / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Fichier introuvable")
        
        file_path.unlink()
        
        return {
            "status": "success",
            "message": f"Fichier {filename} supprimé",
            "filename": filename
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Vérifie l'état de santé du système"""
    try:
        import chromadb
        
        # Vérification ChromaDB
        chroma_client = chromadb.PersistentClient(path="./chroma")
        try:
            collection = chroma_client.get_collection("handbook")
            doc_count = collection.count()
            chroma_status = "ok" if doc_count > 0 else "empty"
        except:
            doc_count = 0
            chroma_status = "not_found"
        
        # Vérification Gemini
        gemini_status = "unknown"
        gemini_available = False
        
        if rag_system and rag_system.llm_available:
            try:
                test_result = rag_system.llm.test_connection()
                if test_result.get('status') == 'ok':
                    gemini_status = "ok"
                    gemini_available = True
                else:
                    gemini_status = "error"
            except:
                gemini_status = "unavailable"
        else:
            gemini_status = "not_initialized"
        
        overall_status = "healthy" if (chroma_status == "ok" and gemini_status == "ok") else "degraded"
        
        return HealthResponse(
            status=overall_status,
            chromadb={
                "collection": "handbook",
                "chunks_count": doc_count,
                "status": chroma_status
            },
            gemini={
                "model": os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
                "available": gemini_available,
                "status": gemini_status
            },
            timestamp=time.time()
        )
        
    except Exception as e:
        return HealthResponse(
            status="unhealthy",
            chromadb={"status": "error", "error": str(e)},
            gemini={"status": "error", "error": str(e)},
            timestamp=time.time()
        )

@app.get("/stats", response_model=StatsResponse)
async def get_statistics():
    """Récupère les statistiques du système"""
    if rag_system is None:
        raise HTTPException(status_code=503, detail="Système RAG non initialisé")
    
    try:
        info = rag_system.get_system_info()
        
        return StatsResponse(
            total_documents=info.get('total_documents', 0),
            embedding_model=info.get('embedding_model', 'paraphrase-multilingual-MiniLM-L12-v2'),
            llm_model=info.get('llm_model', 'gemini-2.5-flash'),
            sources=info.get('sources', [])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur: {str(e)}")

@app.post("/index")
async def index_documents(request: IndexRequest):
    """Indexe les documents du dossier documents/"""
    if rag_system is None:
        raise HTTPException(status_code=503, detail="Système RAG non initialisé")
    
    try:
        start_time = time.time()
        
        success = rag_system.index_documents(force_reindex=request.force_reindex)
        
        if success:
            info = rag_system.get_system_info()
            return {
                "status": "success",
                "message": "Documents indexés avec succès",
                "total_documents": info.get('total_documents', 0),
                "time_taken": round(time.time() - start_time, 2)
            }
        else:
            return {
                "status": "failed",
                "message": "L'indexation a échoué",
                "time_taken": round(time.time() - start_time, 2)
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur d'indexation: {str(e)}")

# ============================================================================
# Lancement du serveur
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    print("="*60)
    print("🤖 HR-RAG-ASSISTANT API - Gemini 2.5")
    print("="*60)
    print("📍 Serveur: http://localhost:8000")
    print("📚 Documentation: http://localhost:8000/docs")
    print("🔍 Health check: http://localhost:8000/health")
    print("📤 Upload: POST http://localhost:8000/upload")
    print("="*60)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )