"""
Système RAG complet - VERSION CORRIGÉE AVEC INDEX_DOCUMENTS
✅ Méthode index_documents() ajoutée pour l'upload automatique
✅ Prompt optimisé pour FORCER l'extraction d'information
"""

from typing import List, Dict, Any, Optional
import time
import logging
import warnings
import os
import re

warnings.filterwarnings('ignore')

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class RAGSystem:
    """
    Système RAG complet avec Gemini 2.5 Flash
    ✅ Version COMPLÈTE avec index_documents()
    """
    
    def __init__(self):
        """Initialise le système RAG avec tous ses composants"""
        logger.info("🚀 Initialisation du système RAG avec Gemini...")
        
        self.chunk_size = 1500
        self.chunk_overlap = 300
        self.top_k = 5
        
        self._init_document_loader()
        self._init_vector_store()
        self._init_llm()
        
        logger.info("✅ Système RAG initialisé avec succès!")
    
    def _init_document_loader(self):
        """Initialise le chargeur de documents"""
        try:
            from src.data_processing.document_loader import DocumentLoader
            self.document_loader = DocumentLoader()
            logger.info("✅ DocumentLoader initialisé")
        except Exception as e:
            logger.error(f"❌ Erreur DocumentLoader: {e}")
            self.document_loader = None
    
    def _init_vector_store(self):
        """Initialise la base vectorielle ChromaDB"""
        try:
            from src.vector_store.vector_db import VectorDB
            self.vector_db = VectorDB()
            logger.info("✅ VectorDB initialisée")
        except Exception as e:
            logger.error(f"❌ Erreur VectorDB: {e}")
            self.vector_db = None
    
    def _init_llm(self):
        """Initialise Gemini 2.5 Flash"""
        self.llm = None
        self.llm_available = False
        
        try:
            from src.generation.llm_model import GeminiLLM
            self.llm = GeminiLLM()
            
            test = self.llm.test_connection()
            if test['status'] == 'ok':
                self.llm_available = True
                logger.info(f"✅ Gemini initialisé : {test.get('model', 'gemini-2.5-flash')}")
            else:
                logger.warning(f"⚠️ Gemini : {test.get('message', 'Test échoué')}")
                
        except Exception as e:
            logger.error(f"❌ Gemini non disponible: {e}")
    
    # ========================================================================
    # ✅ NOUVELLE MÉTHODE : INDEX_DOCUMENTS (MANQUANTE AVANT)
    # ========================================================================
    
    def index_documents(self, force_reindex: bool = False) -> bool:
        """
        ✅ MÉTHODE AJOUTÉE : Indexe les documents du dossier documents/
        
        Args:
            force_reindex: Si True, réindexe même si des documents existent déjà
            
        Returns:
            True si succès, False sinon
        """
        try:
            logger.info("="*80)
            logger.info("🔄 DÉBUT DE L'INDEXATION")
            logger.info("="*80)
            
            # Vérifier les composants
            if not self.document_loader:
                logger.error("❌ DocumentLoader non disponible")
                return False
            
            if not self.vector_db:
                logger.error("❌ VectorDB non disponible")
                return False
            
            # Vérifier si base déjà remplie
            stats = self.vector_db.get_stats()
            existing_count = stats.get('total_documents', 0)
            
            if existing_count > 0 and not force_reindex:
                logger.info(f"ℹ️ Base déjà indexée ({existing_count} chunks)")
                logger.info("💡 Utilisez force_reindex=True pour réindexer")
                return True
            
            # Si force_reindex, vider la base
            if force_reindex and existing_count > 0:
                logger.info(f"🗑️ Suppression des {existing_count} chunks existants...")
                try:
                    # Utiliser delete_collection() qui recrée automatiquement
                    self.vector_db.delete_collection()
                    logger.info("✅ Base vidée et recréée")
                except Exception as e:
                    logger.error(f"❌ Erreur vidage: {e}")
                    return False
            
            # 1. Charger les documents
            logger.info("\n📄 ÉTAPE 1 : Chargement des documents")
            documents = self.document_loader.load_documents()
            
            if not documents:
                logger.error("❌ Aucun document chargé")
                return False
            
            logger.info(f"✅ {len(documents)} document(s) chargé(s)")
            
            # 2. Découper en chunks
            logger.info("\n✂️ ÉTAPE 2 : Découpage en chunks")
            from src.data_processing.text_splitter import TextSplitter
            
            splitter = TextSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap
            )
            
            chunks = splitter.split_documents(documents)
            
            if not chunks:
                logger.error("❌ Aucun chunk créé")
                return False
            
            logger.info(f"✅ {len(chunks)} chunks créés")
            
            # Statistiques chunks
            chunk_stats = splitter.get_stats(chunks)
            logger.info(f"📊 Stats chunks :")
            logger.info(f"   - Important: {chunk_stats.get('important_chunks', 0)}")
            logger.info(f"   - Taille moy: {chunk_stats.get('avg_size', 0)} chars")
            logger.info(f"   - Total: {chunk_stats.get('total_chars', 0):,} chars")
            
            # 3. Indexer dans ChromaDB
            logger.info("\n🔍 ÉTAPE 3 : Indexation dans ChromaDB")
            
            success = self.vector_db.add_documents(chunks)
            
            if not success:
                logger.error("❌ Échec de l'indexation")
                return False
            
            # Vérification finale
            final_stats = self.vector_db.get_stats()
            final_count = final_stats.get('total_documents', 0)
            
            logger.info(f"\n✅ INDEXATION RÉUSSIE")
            logger.info(f"   - {final_count} chunks indexés")
            logger.info(f"   - Sources: {', '.join(final_stats.get('sources', []))}")
            logger.info("="*80)
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur indexation: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # ========================================================================
    # MÉTHODES EXISTANTES (INCHANGÉES)
    # ========================================================================
    
    def query(self, question: str) -> Dict[str, Any]:
        """
        Exécute une requête RAG complète
        """
        start_time = time.time()
        
        logger.info(f"\n🔍 Question: {question}")
        
        if not question or not question.strip():
            return self._error_response(question, "Question vide")
        
        if not self.vector_db:
            return self._error_response(question, "Base vectorielle non disponible")
        
        try:
            # 1. Recherche
            logger.info("📖 Recherche de documents...")
            search_start = time.time()
            
            retrieved_docs = self.vector_db.search(question, k=self.top_k)
            search_time = time.time() - search_start
            
            if not retrieved_docs:
                logger.warning("⚠️ Aucun document pertinent trouvé")
                return {
                    'question': question,
                    'answer': "Je n'ai trouvé aucune information pertinente dans les documents.",
                    'sources': [],
                    'model_used': self._get_model_name(),
                    'confidence': 0.0,
                    'stats': {
                        'search_time': search_time,
                        'generation_time': 0,
                        'total_time': time.time() - start_time,
                        'chunks_found': 0
                    }
                }
            
            logger.info(f"✅ {len(retrieved_docs)} documents trouvés en {search_time:.2f}s")
            
            # 2. Confiance
            confidence = self._calculate_confidence(retrieved_docs)
            
            # 3. Génération avec Gemini
            if not self.llm_available:
                return self._fallback_response(question, retrieved_docs, search_time, start_time)
            
            logger.info("🤖 Génération avec Gemini...")
            gen_start = time.time()
            
            prompt = self._create_optimized_prompt(question, retrieved_docs)
            
            answer = self.llm.generate(prompt)
            gen_time = time.time() - gen_start
            
            # Post-traitement
            answer = self._post_process_answer(answer, question, retrieved_docs)
            
            logger.info(f"✅ Réponse générée en {gen_time:.2f}s")
            
            return {
                'question': question,
                'answer': answer,
                'sources': retrieved_docs,
                'model_used': self._get_model_name(),
                'confidence': confidence,
                'stats': {
                    'search_time': search_time,
                    'generation_time': gen_time,
                    'total_time': time.time() - start_time,
                    'chunks_found': len(retrieved_docs)
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la requête: {e}")
            return self._error_response(question, str(e), time.time() - start_time)
    
    def _create_optimized_prompt(self, question: str, documents: List[Dict[str, Any]]) -> str:
        """Prompt optimisé pour extraction forcée"""
        
        context_parts = []
        for i, doc in enumerate(documents[:3], 1):
            content = doc.get('content', '')
            source = doc.get('metadata', {}).get('source', 'Document')
            context_parts.append(f"[DOCUMENT {i} - {source}]\n{content}\n")
        
        context = "\n".join(context_parts)
        
        prompt = f"""Tu es un assistant RH spécialisé dans l'extraction d'information.

DOCUMENTS FOURNIS:
{context}

QUESTION: {question}

INSTRUCTIONS CRITIQUES:
1. Les documents ci-dessus contiennent l'information recherchée
2. Tu DOIS extraire l'information EXACTE des documents
3. COPIE TEXTUELLEMENT les noms, titres, et informations
4. Ne dis JAMAIS "information non disponible" si elle est dans les documents
5. Si plusieurs personnes sont listées, liste-les TOUTES

RÉPONDS MAINTENANT en français, de manière directe et précise:
"""
        
        return prompt
    
    def _post_process_answer(self, answer: str, question: str, docs: List[Dict]) -> str:
        """Post-traitement amélioré"""
        if not answer:
            return "Je n'ai pas pu générer une réponse."
        
        answer = answer.replace("RÉPONSE:", "").replace("Réponse:", "").replace("R:", "").strip()
        
        negative_phrases = [
            "information n'est pas disponible",
            "je ne trouve pas",
            "documents ne mentionnent pas",
            "aucune information"
        ]
        
        answer_lower = answer.lower()
        
        if any(phrase in answer_lower for phrase in negative_phrases):
            logger.warning("⚠️ Gemini a répondu 'non disponible' - extraction manuelle...")
            manual_answer = self._manual_extraction(question, docs)
            if manual_answer:
                logger.info("✅ Information extraite manuellement")
                return manual_answer
        
        if answer and answer[0].islower():
            answer = answer[0].upper() + answer[1:]
        
        return answer[:800].strip()
    
    def _manual_extraction(self, question: str, docs: List[Dict]) -> Optional[str]:
        """
        ✅ EXTRACTION MANUELLE AMÉLIORÉE
        Couvre tous les cas où Gemini échoue
        """
        question_lower = question.lower()
        all_content = "\n".join([doc.get('content', '') for doc in docs])
        
        # ========================================
        # DIRECTION
        # ========================================
        if 'directeur général' in question_lower or 'directrice générale' in question_lower:
            match = re.search(r'Directeur Général\s*:\s*([A-Za-zÀ-ÿ\s]+)', all_content, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                return f"{name} est le Directeur Général de NovaTech France SAS."
        
        if 'directeur technique' in question_lower or 'directrice technique' in question_lower:
            match = re.search(r'Directeur Technique\s*:\s*([A-Za-zÀ-ÿ\s]+)', all_content, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                return f"{name} est le Directeur Technique."
        
        if 'directeur rh' in question_lower or 'directeur des ressources humaines' in question_lower:
            match = re.search(r'Directeur RH\s*:\s*([A-Za-zÀ-ÿ\s]+)', all_content, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                return f"{name} est le Directeur des Ressources Humaines."
        
        if 'membres' in question_lower or 'équipe' in question_lower or 'liste' in question_lower:
            if 'direction' in question_lower:
                directors = re.findall(r'(Directeur[^\n:]+)\s*:\s*([A-Za-zÀ-ÿ\s]+)', all_content, re.IGNORECASE)
                if directors:
                    result = "L'équipe de direction de NovaTech comprend :\n"
                    for title, name in directors[:6]:
                        result += f"• {name.strip()} - {title.strip()}\n"
                    return result.strip()
        
        # ========================================
        # HORAIRES
        # ========================================
        if 'horaire' in question_lower:
            match = re.search(r'(Lundi à [^\n]+)', all_content, re.IGNORECASE)
            if match:
                return f"Les horaires de travail sont : {match.group(1).strip()}"
        
        # ========================================
        # TÉLÉTRAVAIL - ✅ AJOUTÉ
        # ========================================
        if 'télétravail' in question_lower or 'teletravail' in question_lower:
            # Chercher "procédure" ou "comment"
            if 'procédure' in question_lower or 'procedure' in question_lower or 'comment' in question_lower:
                # Extraire toute la section télétravail
                lines = all_content.split('\n')
                teletravail_section = []
                in_section = False
                
                for i, line in enumerate(lines):
                    line_lower = line.lower()
                    
                    # Détecter début de section
                    if 'télétravail' in line_lower or 'teletravail' in line_lower:
                        in_section = True
                        continue
                    
                    # Collecter les lignes de la section
                    if in_section:
                        line_stripped = line.strip()
                        
                        # Arrêter si nouvelle section majeure
                        if line_stripped and i > 0:
                            prev_line = lines[i-1].strip()
                            # Si ligne vide avant ET ligne courte en majuscules/gras
                            if not prev_line and len(line_stripped) < 50 and not line_stripped.startswith('•'):
                                # Possible nouveau titre
                                if any(kw in line_lower for kw in ['congé', 'salaire', 'avantage', 'horaire', 'absence']):
                                    break
                        
                        if line_stripped:
                            teletravail_section.append(line_stripped)
                        
                        # Arrêter après 15 lignes max
                        if len(teletravail_section) > 15:
                            break
                
                if teletravail_section:
                    result = "**Procédure de télétravail chez NovaTech** :\n\n"
                    result += "\n".join(teletravail_section[:12])  # Max 12 lignes
                    return result
            
            # Question simple sur jours autorisés
            if 'jours' in question_lower or 'combien' in question_lower:
                match = re.search(r'(\d+)\s*jours?\s+par semaine', all_content, re.IGNORECASE)
                if match:
                    days = match.group(1)
                    return f"Le télétravail est autorisé jusqu'à {days} jours par semaine chez NovaTech."
        
        # ========================================
        # ÉQUIPEMENT - ✅ AJOUTÉ
        # ========================================
        if 'équipement' in question_lower or 'equipement' in question_lower:
            # Chercher section équipement
            lines = all_content.split('\n')
            equipment_section = []
            in_section = False
            
            for i, line in enumerate(lines):
                line_lower = line.lower()
                
                # Détecter début
                if 'équipement fourni' in line_lower or 'equipement fourni' in line_lower:
                    in_section = True
                    continue
                
                # Collecter
                if in_section:
                    line_stripped = line.strip()
                    
                    # Arrêter si nouveau titre
                    if line_stripped and i > 0:
                        prev_line = lines[i-1].strip()
                        if not prev_line and len(line_stripped) < 50:
                            if any(kw in line_lower for kw in ['télétravail', 'congé', 'salaire', 'horaire']):
                                break
                    
                    if line_stripped:
                        equipment_section.append(line_stripped)
                    
                    if len(equipment_section) > 10:
                        break
            
            if equipment_section:
                result = "**Équipement fourni par NovaTech** :\n\n"
                result += "\n".join(equipment_section[:8])
                return result
        
        # ========================================
        # VALEURS
        # ========================================
        if 'valeur' in question_lower:
            if 'Nos valeurs' in all_content or 'valeurs' in all_content.lower():
                lines = all_content.split('\n')
                values = []
                in_values_section = False
                for line in lines:
                    if 'valeur' in line.lower():
                        in_values_section = True
                        continue
                    if in_values_section:
                        line_stripped = line.strip()
                        if line_stripped.startswith('-') or line_stripped.startswith('•'):
                            values.append(line_stripped.lstrip('-•').strip())
                        elif line_stripped and not values:
                            continue
                        elif values and len(values) > 2:
                            # Si on a déjà des valeurs et ligne vide, possiblement fin de section
                            if not line_stripped:
                                break
                
                if values:
                    result = "Les valeurs de NovaTech sont :\n"
                    for value in values[:6]:
                        result += f"• {value}\n"
                    return result.strip()
        
        return None
    
    def _calculate_confidence(self, documents: List[Dict[str, Any]]) -> float:
        """Calcule le score de confiance"""
        if not documents:
            return 0.0
        
        scores = []
        for doc in documents:
            distance = doc.get('distance', 1.0)
            similarity = max(0, min(1, 1 - distance / 2))
            scores.append(similarity)
        
        weights = [1.0, 0.7, 0.5, 0.3, 0.2][:len(scores)]
        weighted_sum = sum(s * w for s, w in zip(scores, weights))
        confidence = weighted_sum / sum(weights)
        
        return round(confidence, 3)
    
    def _get_model_name(self) -> str:
        """Retourne le nom du modèle"""
        if not self.llm_available:
            return "N/A"
        return os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    
    def _error_response(self, question: str, error: str, total_time: float = 0) -> Dict[str, Any]:
        """Réponse d'erreur"""
        return {
            'question': question,
            'answer': f"Erreur: {error}",
            'sources': [],
            'model_used': self._get_model_name(),
            'confidence': 0.0,
            'stats': {
                'search_time': 0,
                'generation_time': 0,
                'total_time': total_time,
                'chunks_found': 0
            }
        }
    
    def _fallback_response(self, question: str, docs: List[Dict], 
                          search_time: float, start_time: float) -> Dict[str, Any]:
        """Réponse de secours"""
        answer = self._manual_extraction(question, docs)
        
        if not answer:
            answer = "Gemini non disponible. Configurez GOOGLE_API_KEY dans .env."
        
        return {
            'question': question,
            'answer': answer,
            'sources': docs,
            'model_used': "N/A",
            'confidence': self._calculate_confidence(docs),
            'stats': {
                'search_time': search_time,
                'generation_time': 0,
                'total_time': time.time() - start_time,
                'chunks_found': len(docs)
            }
        }
    
    def get_system_info(self) -> Dict[str, Any]:
        """Informations système"""
        try:
            info = {
                'llm_provider': 'Gemini',
                'llm_model': self._get_model_name(),
                'llm_available': self.llm_available,
                'embedding_model': 'paraphrase-multilingual-MiniLM-L12-v2',
                'chunk_size': self.chunk_size,
                'chunk_overlap': self.chunk_overlap,
                'top_k': self.top_k
            }
            
            if self.vector_db:
                stats = self.vector_db.get_stats()
                info.update({
                    'total_documents': stats.get('total_documents', 0),
                    'sources': stats.get('sources', [])
                })
            
            return info
            
        except Exception as e:
            return {'error': str(e)}
    
    def test_system(self) -> Dict[str, Any]:
        """Teste tous les composants"""
        results = {
            'document_loader': '❌',
            'vector_db': '❌',
            'gemini': '❌',
            'chunks_in_db': 0
        }
        
        if self.document_loader:
            try:
                docs = self.document_loader.load_documents()
                results['document_loader'] = f'✅ ({len(docs)} docs)'
            except:
                pass
        
        if self.vector_db:
            try:
                stats = self.vector_db.get_stats()
                count = stats.get('total_documents', 0)
                results['chunks_in_db'] = count
                results['vector_db'] = f'✅ ({count} chunks)'
            except:
                pass
        
        if self.llm_available:
            results['gemini'] = '✅'
        
        return results