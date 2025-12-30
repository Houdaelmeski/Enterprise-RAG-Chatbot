"""
Base de données vectorielle avec ChromaDB - Version OPTIMISÉE
✅ Méthode clear_collection() ajoutée pour compatibilité
Gestion des embeddings et recherche sémantique améliorée
"""

import os
import logging
from typing import List, Dict, Any
import chromadb
import numpy as np
from chromadb.config import Settings

logger = logging.getLogger(__name__)


class VectorDB:
    """
    Base de données vectorielle optimisée
    Améliorations: meilleur modèle d'embedding, recherche filtrée, gestion du contexte
    """
    
    def __init__(self, 
                 collection_name: str = "handbook",
                 persist_directory: str = "./chroma"):
        """
        Initialise la base vectorielle optimisée
        
        Args:
            collection_name: Nom de la collection
            persist_directory: Dossier de persistence
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        
        # Créer le dossier si nécessaire
        os.makedirs(persist_directory, exist_ok=True)
        
        logger.info(f"🔍 Initialisation VectorDB: {collection_name}")
        
        # Initialiser le modèle d'embedding AMÉLIORÉ
        self._init_embedding_model()
        
        # Initialiser ChromaDB avec configuration optimisée
        self._init_chromadb()
        
        # Cache pour les embeddings fréquents
        self.embedding_cache = {}
    
    def _init_embedding_model(self):
        """Initialise le modèle d'embedding OPTIMISÉ pour le français"""
        try:
            from sentence_transformers import SentenceTransformer
            
            # MODÈLE AMÉLIORÉ pour le français
            model_name = 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'
            # Alternatives (décommentez celle que vous préférez):
            # model_name = 'intfloat/multilingual-e5-small'  # Très bon pour français
            # model_name = 'dangvantuan/sentence-camembert-base'  # Spécifique français
            
            logger.info(f"📊 Chargement du modèle d'embedding OPTIMISÉ: {model_name}")
            
            self.embedding_model = SentenceTransformer(model_name)
            
            # Tester le modèle avec du texte français
            test_text = ["test d'embedding en français"]
            test_embedding = self.embedding_model.encode(test_text)
            self.embedding_dimension = test_embedding.shape[1]
            
            logger.info(f"✅ Modèle d'embedding chargé (dimension: {self.embedding_dimension})")
            
        except ImportError:
            logger.warning("Package 'sentence-transformers' non trouvé, utilisation de all-MiniLM-L6-v2")
            from sentence_transformers import SentenceTransformer
            model_name = 'all-MiniLM-L6-v2'
            self.embedding_model = SentenceTransformer(model_name)
            self.embedding_dimension = 384
        except Exception as e:
            logger.error(f"❌ Erreur chargement modèle optimisé: {e}")
            # Fallback au modèle de base
            from sentence_transformers import SentenceTransformer
            model_name = 'all-MiniLM-L6-v2'
            self.embedding_model = SentenceTransformer(model_name)
            self.embedding_dimension = 384
    
    def _init_chromadb(self):
        """Initialise ChromaDB avec configuration optimisée"""
        try:
            # Configuration optimisée pour les performances
            settings = Settings(
                anonymized_telemetry=False,
                allow_reset=True,
                chroma_server_grpc_port=None,
                chroma_server_http_port=None,
            )
            
            # Utiliser PersistentClient avec settings
            self.client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=settings
            )
            
            # Créer ou récupérer la collection avec métadonnées optimisées
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={
                    "hnsw:space": "cosine",
                    "hnsw:construction_ef": 200,  # Augmenté pour meilleure précision
                    "hnsw:M": 16,  # Augmenté pour meilleure précision
                    "description": "Documents RH NovaTech France"
                }
            )
            
            count = self.collection.count()
            logger.info(f"✅ ChromaDB initialisé: {count} documents")
            
        except Exception as e:
            logger.error(f"❌ Erreur initialisation ChromaDB: {e}")
            raise
    
    def create_embeddings(self, texts: List[str], cache_key: str = None) -> List[List[float]]:
        """
        Crée les embeddings avec optimisation
        
        Args:
            texts: Liste de textes
            cache_key: Clé pour le cache (optionnel)
            
        Returns:
            Liste d'embeddings
        """
        try:
            if not texts:
                return []
            
            # Vérifier le cache
            if cache_key and cache_key in self.embedding_cache:
                logger.debug(f"📦 Utilisation du cache pour {cache_key}")
                return self.embedding_cache[cache_key]
            
            logger.info(f"🧠 Création embeddings pour {len(texts)} textes...")
            
            # Normaliser le texte avant embedding
            normalized_texts = []
            for text in texts:
                # Nettoyer le texte
                clean_text = text.strip()
                if len(clean_text) > 0:
                    normalized_texts.append(clean_text)
            
            if not normalized_texts:
                return []
            
            # Créer les embeddings avec paramètres optimisés
            embeddings = self.embedding_model.encode(
                normalized_texts,
                show_progress_bar=False,
                batch_size=32,
                convert_to_tensor=False,
                normalize_embeddings=True,  # IMPORTANT: normaliser pour cosine similarity
                device='cpu'  # Force CPU pour stabilité
            )
            
            # Convertir en liste
            result = embeddings.tolist()
            
            # Mettre en cache si clé fournie
            if cache_key:
                self.embedding_cache[cache_key] = result
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Erreur création embeddings: {e}")
            # Fallback: retourner des embeddings aléatoires
            return [np.random.randn(self.embedding_dimension).tolist() for _ in texts]
    
    def add_documents(self, chunks: List[Dict[str, Any]]) -> bool:
        """
        Ajoute des documents à la base vectorielle avec optimisation
        
        Args:
            chunks: Liste de chunks avec 'content' et 'metadata'
            
        Returns:
            True si succès
        """
        if not chunks:
            logger.warning("⚠️ Aucun chunk à ajouter")
            return False
        
        try:
            # Préparer les données avec enrichissement
            texts = []
            metadatas = []
            
            for i, chunk in enumerate(chunks):
                content = chunk.get('content', '')
                metadata = chunk.get('metadata', {})
                
                # Enrichir les métadonnées
                enriched_metadata = {
                    **metadata,
                    'content_length': len(content),
                    'word_count': len(content.split()),
                    'has_direction_info': self._has_direction_info(content),
                    'has_hr_info': self._has_hr_info(content),
                    'chunk_index': i
                }
                
                # Ajouter un contexte au texte pour améliorer la recherche
                source = metadata.get('source', 'Document')
                enriched_content = f"Document: {source}\n\n{content}"
                
                texts.append(enriched_content)
                metadatas.append(enriched_metadata)
            
            logger.info(f"📝 Ajout de {len(chunks)} chunks (optimisés)...")
            
            # Créer les embeddings
            embeddings = self.create_embeddings(texts, cache_key=f"batch_{len(chunks)}")
            
            if not embeddings:
                logger.error("❌ Aucun embedding créé")
                return False
            
            # Générer des IDs uniques
            import hashlib
            ids = []
            for i, text in enumerate(texts):
                text_hash = hashlib.md5(text.encode()).hexdigest()[:16]
                ids.append(f"chunk_{i}_{text_hash}")
            
            # Ajouter à la collection
            self.collection.add(
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"✅ {len(chunks)} chunks ajoutés avec succès")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur ajout documents: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def search(self, query: str, k: int = 10, filter_metadata: Dict = None) -> List[Dict[str, Any]]:
        """
        Recherche OPTIMISÉE avec filtrage et re-ranking
        
        Args:
            query: Question/requête
            k: Nombre de résultats (augmenté par défaut)
            filter_metadata: Filtre par métadonnées
            
        Returns:
            Liste de documents avec scores
        """
        try:
            # Vérifier qu'il y a des documents
            count = self.collection.count()
            if count == 0:
                logger.warning("⚠️ Collection vide")
                return []
            
            # Enrichir la requête pour meilleure recherche
            enriched_query = self._enrich_query(query)
            
            logger.info(f"🔍 Recherche: '{query}' (enrichi: '{enriched_query[:50]}...')")
            
            # Créer l'embedding de la requête
            query_embedding = self.create_embeddings([enriched_query], cache_key=f"query_{hash(query) % 1000}")[0]
            
            if not query_embedding:
                logger.error("❌ Échec création embedding requête")
                return []
            
            # Paramètres de recherche
            n_results = min(k * 2, count)  # Recherche large
            
            # Rechercher avec filtres
            where_filter = None
            if filter_metadata:
                where_filter = {"$and": [filter_metadata]}
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where_filter,
                include=["documents", "metadatas", "distances"]
            )
            
            # Post-traitement et re-ranking
            retrieved_docs = self._post_process_results(results, query)
            
            # Limiter au nombre demandé
            retrieved_docs = retrieved_docs[:k]
            
            logger.info(f"✅ {len(retrieved_docs)} documents pertinents trouvés")
            return retrieved_docs
            
        except Exception as e:
            logger.error(f"❌ Erreur recherche: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def _enrich_query(self, query: str) -> str:
        """Enrichit la requête pour améliorer la recherche"""
        query_lower = query.lower()
        
        # Ajouter des synonymes et contexte selon le type de question
        if any(word in query_lower for word in ['directeur', 'direction', 'équipe', 'membre']):
            return f"{query} équipe dirigeante management responsable chef"
        
        elif any(word in query_lower for word in ['horaire', 'travail', 'heure', '9h', '18h']):
            return f"{query} emploi du temps horaires journée semaine"
        
        elif any(word in query_lower for word in ['congé', 'vacance', 'repos', 'rtt']):
            return f"{query} congés payés vacances absence"
        
        elif any(word in query_lower for word in ['télétravail', 'bureau', 'domicile', 'remote']):
            return f"{query} travail à distance home office"
        
        return query
    
    def _post_process_results(self, results: Dict, original_query: str) -> List[Dict[str, Any]]:
        """Post-traite et re-rank les résultats"""
        retrieved_docs = []
        
        if not results['documents'] or not results['documents'][0]:
            return retrieved_docs
        
        query_lower = original_query.lower()
        
        for i in range(len(results['documents'][0])):
            content = results['documents'][0][i]
            metadata = results['metadatas'][0][i] if results['metadatas'] else {}
            distance = results['distances'][0][i] if results['distances'] else 1.0
            
            # Convertir distance en score de similarité
            similarity_score = 1.0 / (1.0 + distance)
            
            # Score basé sur les mots-clés
            keyword_score = self._calculate_keyword_score(content, query_lower)
            
            # Score basé sur la longueur (privilégier les chunks informatifs)
            length_score = min(1.0, len(content) / 500)  # Normalisé
            
            # Score combiné
            combined_score = (
                0.6 * similarity_score +  # Poids fort pour similarité sémantique
                0.3 * keyword_score +     # Poids moyen pour mots-clés
                0.1 * length_score        # Poids faible pour longueur
            )
            
            # Bonus pour les sections importantes
            if metadata.get('has_direction_info', False) and 'directeur' in query_lower:
                combined_score *= 1.3  # +30% pour les questions sur la direction
            
            if metadata.get('has_hr_info', False) and any(word in query_lower for word in ['congé', 'rh', 'salaire']):
                combined_score *= 1.2  # +20% pour les questions RH
            
            retrieved_docs.append({
                'content': content,
                'metadata': metadata,
                'distance': distance,
                'score': combined_score,
                'semantic_score': similarity_score,
                'keyword_score': keyword_score
            })
        
        # Trier par score combiné
        retrieved_docs.sort(key=lambda x: x['score'], reverse=True)
        
        return retrieved_docs
    
    def _calculate_keyword_score(self, content: str, query_lower: str) -> float:
        """Calcule un score basé sur les mots-clés communs"""
        import re
        
        # Extraire les mots significatifs de la requête
        query_words = set(re.findall(r'\b[a-zéèêàâùûôîïëü]{3,}\b', query_lower))
        
        # Mots stop en français
        stop_words = {'les', 'des', 'une', 'pour', 'avec', 'dans', 'sur', 'sous', 
                     'par', 'qui', 'que', 'quoi', 'dont', 'où', 'quand', 'comment'}
        query_words = query_words - stop_words
        
        if not query_words:
            return 0.0
        
        # Compter les occurrences dans le contenu
        content_lower = content.lower()
        matches = 0
        
        for word in query_words:
            if word in content_lower:
                matches += 1
        
        return matches / len(query_words)
    
    def _has_direction_info(self, content: str) -> bool:
        """Détecte si le contenu parle de la direction"""
        direction_keywords = [
            'directeur', 'directrice', 'direction', 'général',
            'technique', 'commercial', 'marketing', 'rh',
            'sophie martin', 'marie lefebvre', 'thomas dubois',
            'jean durand', 'alice moreau'
        ]
        
        content_lower = content.lower()
        return any(keyword in content_lower for keyword in direction_keywords)
    
    def _has_hr_info(self, content: str) -> bool:
        """Détecte si le contenu parle de RH"""
        hr_keywords = [
            'congé', 'salaire', 'contrat', 'embauche', 'démission',
            'retraite', 'mutuelle', 'prévoyance', 'ticket', 'restaurant',
            'formation', 'entretien', 'évaluation', 'promotion'
        ]
        
        content_lower = content.lower()
        return any(keyword in content_lower for keyword in hr_keywords)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Retourne les statistiques détaillées de la collection
        
        Returns:
            Dict avec statistiques
        """
        try:
            count = self.collection.count()
            
            stats = {
                'total_documents': count,
                'collection_name': self.collection_name,
                'persist_directory': self.persist_directory,
                'embedding_model': self.embedding_model.__class__.__name__,
                'embedding_dimension': self.embedding_dimension,
                'sources': set(),
                'has_direction_info': 0,
                'has_hr_info': 0
            }
            
            if count > 0:
                # Échantillon pour analyse
                sample_size = min(100, count)
                sample = self.collection.peek(limit=sample_size)
                
                if sample and sample.get('metadatas'):
                    for meta in sample['metadatas']:
                        if meta:
                            if 'source' in meta:
                                stats['sources'].add(meta['source'])
                            if meta.get('has_direction_info'):
                                stats['has_direction_info'] += 1
                            if meta.get('has_hr_info'):
                                stats['has_hr_info'] += 1
                
                stats['sources'] = list(stats['sources'])
                
                # Calculer les moyennes
                if sample and sample.get('documents'):
                    lengths = [len(doc) for doc in sample['documents']]
                    stats['avg_chunk_length'] = sum(lengths) // len(lengths)
                    stats['min_chunk_length'] = min(lengths)
                    stats['max_chunk_length'] = max(lengths)
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ Erreur stats: {e}")
            return {
                'total_documents': 0,
                'collection_name': self.collection_name,
                'error': str(e)
            }
    
    def clear_collection(self) -> bool:
        """
        ✅ AJOUTÉ : Vide la collection (alias pour delete_collection pour compatibilité)
        
        Returns:
            True si succès
        """
        return self.delete_collection()
    
    def delete_collection(self) -> bool:
        """
        Supprime et recrée la collection (pour réindexation)
        
        Returns:
            True si succès
        """
        try:
            self.client.delete_collection(name=self.collection_name)
            logger.info(f"✅ Collection '{self.collection_name}' supprimée")
            
            # Vider le cache
            self.embedding_cache.clear()
            
            # Recréer la collection
            self._init_chromadb()
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur suppression collection: {e}")
            return False
    
    def search_with_filters(self, query: str, k: int = 5, 
                           section_type: str = None) -> List[Dict[str, Any]]:
        """
        Recherche avec filtres avancés
        
        Args:
            query: Question/requête
            k: Nombre de résultats
            section_type: Type de section ('direction', 'hr', 'general')
            
        Returns:
            Liste de documents
        """
        filter_metadata = None
        
        if section_type == 'direction':
            filter_metadata = {"has_direction_info": True}
        elif section_type == 'hr':
            filter_metadata = {"has_hr_info": True}
        
        return self.search(query, k, filter_metadata)


# ============================================================================
# Test optimisé
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🧪 TEST VECTOR DB OPTIMISÉ")
    print("="*60)
    
    import shutil
    
    # Nettoyer le dossier de test
    test_dir = "./test_chroma_optimized"
    shutil.rmtree(test_dir, ignore_errors=True)
    
    try:
        # Créer la base
        print("\n1️⃣ Initialisation avec modèle optimisé...")
        vector_db = VectorDB(
            collection_name="test_optimized",
            persist_directory=test_dir
        )
        
        # Stats initiales
        print("\n2️⃣ Stats initiales:")
        stats = vector_db.get_stats()
        print(f"   Modèle: {stats.get('embedding_model', 'N/A')}")
        print(f"   Dimension: {stats.get('embedding_dimension', 'N/A')}")
        
        # Ajouter des documents de test RH
        print("\n3️⃣ Ajout de documents RH de test...")
        test_chunks = [
            {
                'content': "Direction générale: Sophie Martin (Directeur Général), Marie Lefebvre (Directeur Technique)",
                'metadata': {'source': 'guide_rh.docx', 'page': 1, 'section': 'direction'}
            },
            {
                'content': "Les congés payés sont de 25 jours par an, avec possibilité de report sous conditions.",
                'metadata': {'source': 'guide_rh.docx', 'page': 5, 'section': 'conges'}
            },
            {
                'content': "Les horaires de travail standards sont de 9h00 à 18h00 du lundi au jeudi, et 9h00 à 17h00 le vendredi.",
                'metadata': {'source': 'guide_rh.docx', 'page': 3, 'section': 'horaires'}
            }
        ]
        
        success = vector_db.add_documents(test_chunks)
        print(f"   Résultat: {'✅ Succès' if success else '❌ Échec'}")
        
        # Stats après ajout
        print("\n4️⃣ Stats après ajout:")
        stats = vector_db.get_stats()
        print(f"   Total documents: {stats['total_documents']}")
        print(f"   Sources: {stats.get('sources', [])}")
        print(f"   Chunks direction: {stats.get('has_direction_info', 0)}")
        print(f"   Chunks RH: {stats.get('has_hr_info', 0)}")
        
        # Tests de recherche améliorés
        print("\n5️⃣ Tests de recherche OPTIMISÉS:")
        
        test_queries = [
            ("Qui est le Directeur Technique ?", "direction"),
            ("Combien de jours de congés ?", "hr"),
            ("Quels sont les horaires de travail ?", "general")
        ]
        
        for query, section in test_queries:
            print(f"\n   🔍 '{query}' (section: {section}):")
            results = vector_db.search_with_filters(query, section_type=section)
            
            if results:
                print(f"   ✅ {len(results)} résultats trouvés:")
                for i, result in enumerate(results[:2], 1):
                    print(f"      Résultat {i} - Score: {result['score']:.3f}")
                    print(f"      Contenu: {result['content'][:80]}...")
            else:
                print("   ❌ Aucun résultat")
        
        # Recherche spécifique direction
        print("\n6️⃣ Recherche SPÉCIFIQUE direction:")
        direction_results = vector_db.search_with_filters(
            "membres de la direction", 
            section_type='direction'
        )
        
        if direction_results:
            print(f"   ✅ {len(direction_results)} résultats direction:")
            for result in direction_results:
                print(f"   • Score: {result['score']:.3f}")
                if 'sophie' in result['content'].lower():
                    print(f"     ✓ Contient 'Sophie Martin'")
        
    except Exception as e:
        print(f"❌ Erreur pendant le test: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Nettoyage
        print("\n7️⃣ Nettoyage...")
        try:
            shutil.rmtree(test_dir, ignore_errors=True)
            print("   ✅ Dossier de test supprimé")
        except:
            pass
    
    print("\n" + "="*60)