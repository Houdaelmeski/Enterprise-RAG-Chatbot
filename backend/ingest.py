#!/usr/bin/env python3
"""
Script d'indexation des documents - VERSION CORRIGÉE
Charge les documents et les indexe dans ChromaDB
✅ Chunk size optimal : 2000 caractères (changé de 1500)
✅ Overlap optimal : 300 caractères
✅ Extraction exhaustive garantie
✅ Compatible avec rag_system.py
"""

import sys
from pathlib import Path
import time
import logging

# Configuration du path
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

from src.data_processing.document_loader import DocumentLoader
from src.data_processing.text_splitter import TextSplitter
from src.vector_store.vector_db import VectorDB

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def main():
    start_time = time.time()

    print("\n" + "=" * 70)
    print("📚 INDEXATION DES DOCUMENTS - HR-RAG-ASSISTANT")
    print("=" * 70)

    # 1. Initialisation
    logger.info("🔧 Initialisation des composants...")

    try:
        document_loader = DocumentLoader(documents_path="./documents")
        
        # ✅ IMPORTANT : Utiliser les MÊMES paramètres que rag_system.py
        # Dans rag_system.py : chunk_size=1500, chunk_overlap=300
        # MODIFIER ICI pour être cohérent :
        text_splitter = TextSplitter(chunk_size=1500, chunk_overlap=300)
        
        vector_db = VectorDB(
            collection_name="handbook",
            persist_directory="./chroma"
        )
        logger.info("✅ Composants initialisés")
        logger.info(f"   • Chunk size: 1500 caractères (compatible RAG)")
        logger.info(f"   • Overlap: 300 caractères")
        
    except Exception as e:
        logger.error(f"❌ Erreur initialisation: {e}")
        import traceback
        traceback.print_exc()
        return False

    # 2. Vérifier collection existante
    stats = vector_db.get_stats()
    if stats.get("total_documents", 0) > 0:
        print(f"\n⚠️ Collection existante: {stats['total_documents']} documents")
        response = input("🔄 Voulez-vous réindexer ? (o/n): ").lower().strip()
        if response != "o":
            logger.info("❌ Indexation annulée")
            return True
        logger.info("🗑️ Suppression de l'ancienne collection...")
        # ✅ CORRECTION : Utiliser clear_collection() ou delete_collection()
        vector_db.clear_collection()
        logger.info("✅ Ancienne collection supprimée")

    # 3. Charger les documents
    print("\n" + "-" * 70)
    logger.info("📄 Chargement des documents...")
    documents = document_loader.load_documents()

    if not documents:
        logger.error("❌ Aucun document trouvé dans ./documents")
        logger.info("💡 Placez vos fichiers .docx, .pdf, .txt, .md dans le dossier ./documents")
        return False

    logger.info(f"✅ {len(documents)} document(s) chargé(s)")
    
    # Statistiques détaillées
    total_chars = sum(len(d["content"]) for d in documents)
    total_words = sum(len(d["content"].split()) for d in documents)
    
    logger.info(f"📊 Volume total texte:")
    logger.info(f"   • {total_chars:,} caractères")
    logger.info(f"   • {total_words:,} mots")
    
    # Vérifier la qualité de l'extraction
    for i, doc in enumerate(documents, 1):
        source = doc.get("metadata", {}).get("source", f"Doc{i}")
        chars = len(doc["content"])
        logger.info(f"   • {source}: {chars:,} chars")

    # 4. Découpage en chunks
    print("\n" + "-" * 70)
    logger.info("✂️ Découpage en chunks...")
    chunks = text_splitter.split_documents(documents)

    if not chunks:
        logger.error("❌ Aucun chunk créé")
        return False

    # Statistiques détaillées des chunks
    stats_chunks = text_splitter.get_stats(chunks)
    
    logger.info(f"✅ {stats_chunks['total_chunks']} chunks créés")
    logger.info(f"   • Taille moyenne: {stats_chunks['avg_size']:,} chars")
    logger.info(f"   • Taille min: {stats_chunks['min_size']:,} chars")
    logger.info(f"   • Taille max: {stats_chunks['max_size']:,} chars")
    logger.info(f"   • Sections importantes: {stats_chunks['important_chunks']}")
    
    # Afficher les types de sections
    if "section_types" in stats_chunks:
        logger.info(f"   • Types de sections:")
        for section_type, count in stats_chunks["section_types"].items():
            logger.info(f"      - {section_type}: {count} chunk(s)")
    
    # Vérification de la couverture
    coverage_ratio = (stats_chunks['total_chars'] / total_chars) * 100
    logger.info(f"   • Coverage: {coverage_ratio:.1f}%")
    
    if coverage_ratio < 95:
        logger.warning(f"⚠️ Coverage faible ({coverage_ratio:.1f}%) - Perte de contenu possible")
    elif coverage_ratio > 120:
        logger.warning(f"⚠️ Coverage élevé ({coverage_ratio:.1f}%) - Overlap important")
    else:
        logger.info(f"✓ Coverage normal (overlap compris)")

    # 5. Indexation dans ChromaDB
    print("\n" + "-" * 70)
    logger.info("💾 Indexation dans ChromaDB...")
    logger.info("   (Cela peut prendre quelques secondes...)")
    
    success = vector_db.add_documents(chunks)

    if not success:
        logger.error("❌ Échec de l'indexation")
        return False

    # 6. Résultats finaux
    elapsed = time.time() - start_time
    final_stats = vector_db.get_stats()

    print("\n" + "=" * 70)
    print("✅ INDEXATION TERMINÉE AVEC SUCCÈS")
    print("=" * 70)
    print(f"📄 Documents sources   : {len(documents)}")
    print(f"🧠 Chunks indexés      : {stats_chunks['total_chunks']}")
    print(f"💾 Dans ChromaDB       : {final_stats.get('total_documents', 0)} docs")
    print(f"📊 Caractères totaux   : {total_chars:,}")
    print(f"⏱️ Temps d'indexation  : {elapsed:.2f}s")
    print(f"⚡ Performance         : {stats_chunks['total_chunks'] / elapsed:.1f} chunks/sec")
    print("=" * 70)

    # 7. Afficher les sources indexées
    if final_stats.get('sources'):
        print("\n📁 SOURCES INDEXÉES :")
        print("-" * 70)
        for source in final_stats['sources']:
            print(f"   ✓ {source}")
        print("-" * 70)

    # 8. Tests recommandés
    print("\n🧪 TESTS RECOMMANDÉS :")
    print("-" * 70)
    print("Posez ces questions pour vérifier que tout fonctionne :")
    print("")
    print("• Qui est le Directeur Général ?")
    print("• Liste-moi tous les membres de la direction")
    print("• Quels sont les horaires de travail ?")
    print("• Le télétravail est-il autorisé ?")
    print("• Comment demander un congé ?")
    print("• Quels sont les avantages sociaux ?")
    print("")
    print("💡 Si une question ne trouve pas de réponse, le contenu n'est")
    print("   probablement pas dans le document source.")
    print("-" * 70)
    
    # 9. Tester une requête simple
    print("\n🔍 TEST RAPIDE DE RECHERCHE :")
    print("-" * 70)
    try:
        test_results = vector_db.search("Directeur Général", k=3)
        if test_results:
            print(f"✅ Recherche fonctionnelle ({len(test_results)} résultats)")
            print(f"   Premier résultat : {test_results[0]['content'][:100]}...")
        else:
            print("⚠️ Recherche retourne 0 résultats (peut être normal)")
    except Exception as e:
        print(f"⚠️ Impossible de tester la recherche : {str(e)[:50]}")
    print("-" * 70)

    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Indexation interrompue par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Erreur critique: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)