"""
Text Splitter ULTRA-ROBUSTE pour RAG RH
✅ ZÉRO perte de contenu garanti
✅ Découpage optimal pour le RAG
✅ Anti-boucle infinie
✅ Chunks de 2000 caractères (meilleur pour RAG)
"""

import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class TextSplitter:
    """
    Découpage ROBUSTE de documents RH en chunks pour RAG
    ✅ Garantit 0% de perte de contenu
    ✅ Découpage sémantique intelligent
    ✅ Optimisé pour la recherche vectorielle
    """

    def __init__(self, chunk_size: int = 2000, chunk_overlap: int = 300):
        """
        Args:
            chunk_size: Taille cible des chunks (2000 = optimal pour RAG)
            chunk_overlap: Chevauchement entre chunks (300 = bon équilibre)
        """
        self.chunk_size = max(chunk_size, 500)  # Minimum 500 chars
        self.chunk_overlap = min(chunk_overlap, self.chunk_size // 3)  # Max 1/3 du chunk
        
        logger.info(
            f"✂️ TextSplitter configuré : "
            f"chunk={self.chunk_size}, overlap={self.chunk_overlap}"
        )

    def split_text(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Découpe un texte en chunks avec GARANTIE de couverture complète
        
        Returns:
            Liste de chunks avec métadonnées enrichies
        """
        
        if not text or not isinstance(text, str):
            return []

        text = text.strip()
        if not text:
            return []

        text_length = len(text)
        chunks = []
        chunk_id = 0
        position = 0
        
        # Séparateurs par ordre de préférence (du plus fort au plus faible)
        separators = [
            "\n\n\n",  # Triple saut de ligne (sections)
            "\n\n",    # Double saut de ligne (paragraphes)
            "\n",      # Simple saut de ligne
            ". ",      # Fin de phrase
            "! ",      # Exclamation
            "? ",      # Question
            "; ",      # Point-virgule
            ", ",      # Virgule
            " "        # Espace (dernier recours)
        ]
        
        # BOUCLE PRINCIPALE - Parcours GARANTI de tout le texte
        while position < text_length:
            
            # Calculer la fin du chunk actuel
            chunk_end = min(position + self.chunk_size, text_length)
            
            # Si on est à la fin du texte, prendre tout ce qui reste
            if chunk_end >= text_length:
                chunk_text = text[position:].strip()
                
                if chunk_text:  # Éviter les chunks vides
                    section_type = self._detect_section_type(chunk_text)
                    
                    chunks.append({
                        "content": chunk_text,
                        "metadata": {
                            **metadata,
                            "chunk_id": chunk_id,
                            "section_type": section_type,
                            "important_section": section_type != "general",
                            "char_start": position,
                            "char_end": text_length,
                            "chunk_size": len(chunk_text)
                        }
                    })
                
                break  # FIN - tout le texte a été traité
            
            # Chercher un point de coupure naturel
            split_point = self._find_best_split_point(
                text, position, chunk_end, separators
            )
            
            # Extraire le chunk
            chunk_text = text[position:split_point].strip()
            
            # Vérifier que le chunk n'est pas vide
            if not chunk_text:
                # Forcer l'avancement pour éviter boucle infinie
                position = min(position + self.chunk_size, text_length)
                continue
            
            # Détecter le type de section
            section_type = self._detect_section_type(chunk_text)
            
            # Créer le chunk
            chunks.append({
                "content": chunk_text,
                "metadata": {
                    **metadata,
                    "chunk_id": chunk_id,
                    "section_type": section_type,
                    "important_section": section_type != "general",
                    "char_start": position,
                    "char_end": split_point,
                    "chunk_size": len(chunk_text)
                }
            })
            
            chunk_id += 1
            
            # AVANCEMENT GARANTI (ANTI-BOUCLE INFINIE)
            # Calculer la nouvelle position avec overlap
            next_position = split_point - self.chunk_overlap
            
            # Sécurité : TOUJOURS avancer d'au moins 1 caractère
            if next_position <= position:
                next_position = position + max(1, self.chunk_size // 2)
            
            position = min(next_position, text_length)
        
        # VÉRIFICATION FINALE : Coverage à 100%
        if chunks:
            first_start = chunks[0]["metadata"]["char_start"]
            last_end = chunks[-1]["metadata"]["char_end"]
            
            if first_start > 0:
                logger.warning(f"⚠️ {first_start} caractères ignorés au début")
            
            if last_end < text_length:
                logger.warning(f"⚠️ {text_length - last_end} caractères ignorés à la fin")
        
        return chunks
    
    def _find_best_split_point(
        self, 
        text: str, 
        start: int, 
        end: int, 
        separators: List[str]
    ) -> int:
        """
        Trouve le meilleur point de coupure pour un chunk
        
        Returns:
            Position optimale de coupure
        """
        
        # Zone de recherche : du milieu du chunk jusqu'à la fin
        search_start = start + (self.chunk_size // 2)
        
        # Essayer chaque séparateur dans l'ordre de préférence
        for separator in separators:
            # Chercher le séparateur le plus proche de la fin
            pos = text.rfind(separator, search_start, end)
            
            if pos != -1:
                # Positionner après le séparateur
                return pos + len(separator)
        
        # Aucun séparateur trouvé : couper au maximum
        return end
    
    def _detect_section_type(self, text: str) -> str:
        """
        Détecte le type de section RH pour priorité de récupération
        
        Returns:
            Type de section: direction, horaires, teletravail, conges, urgence, general
        """
        
        text_lower = text.lower()
        
        # Direction et équipe
        if any(kw in text_lower for kw in [
            "direction générale", "directeur général", "directrice générale",
            "directeur technique", "directrice technique",
            "équipe de direction", "membres de la direction",
            "comité de direction", "organigramme"
        ]):
            return "direction"
        
        # Horaires de travail
        if any(kw in text_lower for kw in [
            "horaires de travail", "temps de travail", "heures de travail",
            "flexibilité horaire", "horaires flexibles",
            "début de journée", "fin de journée",
            "pause déjeuner", "amplitude horaire"
        ]):
            return "horaires"
        
        # Télétravail
        if any(kw in text_lower for kw in [
            "télétravail", "travail à distance", "remote work",
            "présence au bureau", "home office",
            "équipement fourni", "allocation bureau"
        ]):
            return "teletravail"
        
        # Congés et absences
        if any(kw in text_lower for kw in [
            "congés payés", "congés annuels", "vacances",
            "absence", "repos", "rtt", "jours fériés",
            "congé maladie", "congé maternité"
        ]):
            return "conges"
        
        # Contact et urgence
        if any(kw in text_lower for kw in [
            "urgence", "sécurité", "contact d'urgence",
            "samu", "pompiers", "police",
            "numéro d'urgence", "en cas d'urgence"
        ]):
            return "urgence"
        
        # RH et administratif
        if any(kw in text_lower for kw in [
            "ressources humaines", "service rh",
            "contrat de travail", "bulletin de salaire",
            "mutuelle", "prévoyance", "avantages"
        ]):
            return "rh_admin"
        
        return "general"
    
    def split_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Découpe plusieurs documents en chunks
        
        Returns:
            Liste complète de tous les chunks
        """
        
        all_chunks = []
        logger.info(f"\n✂️ Découpage de {len(documents)} document(s)")
        
        for doc_idx, doc in enumerate(documents):
            try:
                text = doc.get("content", "")
                metadata = doc.get("metadata", {})
                source = metadata.get("source", f"Document_{doc_idx+1}")
                
                if not text:
                    logger.warning(f"⚠️ {source} : contenu vide")
                    continue
                
                # Enrichir le texte avec le nom du document
                enriched_metadata = {
                    **metadata,
                    "document_index": doc_idx
                }
                
                # Découper en chunks
                chunks = self.split_text(text, enriched_metadata)
                
                if not chunks:
                    logger.warning(f"⚠️ {source} : aucun chunk créé")
                    continue
                
                # Statistiques
                important_count = sum(
                    1 for c in chunks 
                    if c["metadata"].get("important_section", False)
                )
                total_chunk_chars = sum(len(c["content"]) for c in chunks)
                coverage_ratio = (total_chunk_chars / len(text)) * 100
                
                logger.info(
                    f"  ✅ {source}:\n"
                    f"     - {len(chunks)} chunks créés\n"
                    f"     - {important_count} sections importantes\n"
                    f"     - Coverage: {coverage_ratio:.1f}% "
                    f"({total_chunk_chars:,} / {len(text):,} chars)"
                )
                
                # Alerte si perte de contenu
                if coverage_ratio < 95:
                    logger.error(
                        f"     ❌ ALERTE : Perte de {100-coverage_ratio:.1f}% du contenu !"
                    )
                
                all_chunks.extend(chunks)
                
            except Exception as e:
                logger.error(f"❌ Erreur découpage {source} : {e}")
                import traceback
                traceback.print_exc()
        
        logger.info(f"\n✅ TOTAL : {len(all_chunks)} chunks créés")
        
        return all_chunks
    
    def get_stats(self, chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calcule les statistiques des chunks
        
        Returns:
            Dictionnaire avec toutes les statistiques
        """
        
        if not chunks:
            return {
                "total_chunks": 0,
                "important_chunks": 0,
                "avg_size": 0,
                "min_size": 0,
                "max_size": 0,
                "total_chars": 0
            }
        
        sizes = [len(c["content"]) for c in chunks]
        important = [
            c for c in chunks 
            if c["metadata"].get("important_section", False)
        ]
        
        # Sections par type
        section_types = {}
        for chunk in chunks:
            section_type = chunk["metadata"].get("section_type", "general")
            section_types[section_type] = section_types.get(section_type, 0) + 1
        
        return {
            "total_chunks": len(chunks),
            "important_chunks": len(important),
            "section_types": section_types,
            "avg_size": sum(sizes) // len(sizes),
            "min_size": min(sizes),
            "max_size": max(sizes),
            "total_chars": sum(sizes),
            "avg_words_per_chunk": sum(len(c["content"].split()) for c in chunks) // len(chunks)
        }


# ============================================================
#  Tests
# ============================================================

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    print("🧪 TEST DU TEXT_SPLITTER CORRIGÉ")
    print("="*80)
    
    # Texte de test
    test_text = """
    Direction Générale
    
    Sophie Martin - Directrice Générale
    Email: sophie.martin@novatech.fr
    
    Marie Lefebvre - Directrice Technique
    Email: marie.lefebvre@novatech.fr
    
    Horaires de Travail
    
    Horaires standards : 9h00 - 18h00 (du lundi au vendredi)
    Pause déjeuner : 12h00 - 14h00
    Flexibilité : Possibilité d'arriver entre 8h30 et 9h30
    
    Télétravail
    
    Jours autorisés : Maximum 2 jours par semaine
    Équipement fourni : Ordinateur portable professionnel
    
    """ * 10  # Répéter pour avoir du contenu
    
    test_doc = {
        "content": test_text,
        "metadata": {
            "source": "test.docx",
            "type": "docx"
        }
    }
    
    # Test de découpage
    splitter = TextSplitter(chunk_size=2000, chunk_overlap=300)
    chunks = splitter.split_documents([test_doc])
    
    print(f"\n✅ {len(chunks)} chunks créés")
    
    # Statistiques
    stats = splitter.get_stats(chunks)
    print(f"\n📊 Statistiques:")
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    # Afficher quelques chunks
    print(f"\n📑 Premiers chunks:")
    for i, chunk in enumerate(chunks[:3]):
        print(f"\n--- Chunk {i+1} ---")
        print(f"Type: {chunk['metadata']['section_type']}")
        print(f"Taille: {len(chunk['content'])} chars")
        print(f"Aperçu: {chunk['content'][:200]}...")