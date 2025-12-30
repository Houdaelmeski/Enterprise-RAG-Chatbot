"""
Test d'extraction DOCX avec auto-détection des fichiers
À placer dans backend/ et exécuter : python test_extraction.py
"""

from pathlib import Path
from docx import Document as DocxDocument

def tester_extraction_complete():
    """Teste l'extraction de tous les DOCX trouvés"""
    
    print("\n" + "="*80)
    print("🔍 TEST D'EXTRACTION AUTOMATIQUE - NOVATECH")
    print("="*80)
    
    # Chercher les fichiers DOCX
    docs_dir = Path("documents")
    if not docs_dir.exists():
        print(f"❌ Dossier 'documents/' non trouvé")
        print(f"📂 Répertoire actuel: {Path.cwd()}")
        return
    
    fichiers_docx = list(docs_dir.glob("*.docx"))
    
    if not fichiers_docx:
        print(f"❌ Aucun fichier .docx trouvé dans {docs_dir.absolute()}")
        return
    
    print(f"\n📁 {len(fichiers_docx)} fichier(s) DOCX trouvé(s):")
    for f in fichiers_docx:
        print(f"   - {f.name}")
    
    # Tester chaque fichier
    for fichier_path in fichiers_docx:
        print("\n" + "-"*80)
        tester_un_fichier(fichier_path)
    
    print("\n" + "="*80)
    print("✅ TEST TERMINÉ")
    print("="*80)


def tester_un_fichier(fichier_path: Path):
    """Teste l'extraction d'un seul fichier"""
    
    print(f"\n📄 FICHIER: {fichier_path.name}")
    print("-" * 40)
    
    try:
        # Charger le document
        doc = DocxDocument(fichier_path)
        
        print(f"📊 Structure:")
        print(f"   Paragraphes: {len(doc.paragraphs)}")
        print(f"   Tables: {len(doc.tables)}")
        
        # Extraire texte complet
        texte_complet = []
        
        # 1. Paragraphes
        for para in doc.paragraphs:
            if para.text.strip():
                texte_complet.append(para.text.strip())
        
        # 2. Tables
        for table_idx, table in enumerate(doc.tables):
            texte_complet.append(f"\n[TABLEAU {table_idx + 1}]")
            for row in table.rows:
                cellules = [cell.text.strip() for cell in row.cells]
                texte_complet.append(" | ".join(cellules))
            texte_complet.append("[FIN TABLEAU]\n")
        
        contenu = "\n".join(texte_complet)
        
        print(f"📏 Longueur totale: {len(contenu)} caractères")
        
        # Tests de mots-clés selon le fichier
        tests = detecter_mots_cles(fichier_path.name, contenu)
        
        print(f"\n🔎 Vérification des mots-clés:")
        tous_ok = True
        for categorie, trouve in tests.items():
            status = "✅" if trouve else "❌"
            print(f"   {status} {categorie}")
            if not trouve:
                tous_ok = False
        
        if tous_ok:
            print(f"\n✅ {fichier_path.name}: Extraction COMPLÈTE")
        else:
            print(f"\n⚠️  {fichier_path.name}: Extraction INCOMPLÈTE")
            print("💡 Certaines informations manquent (probablement dans des tables)")
        
        # Afficher un extrait
        if "Congés" in fichier_path.name or "Conges" in fichier_path.name:
            print(f"\n📝 Extrait (Congés Exceptionnels):")
            afficher_extrait(contenu, ["congés exceptionnels", "décès", "mariage"])
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")


def detecter_mots_cles(nom_fichier: str, contenu: str) -> dict:
    """Détecte les mots-clés selon le type de fichier"""
    
    contenu_lower = contenu.lower()
    
    # Tests selon le fichier
    if "conges" in nom_fichier.lower() or "congés" in nom_fichier.lower():
        return {
            "Acquisition congés (2,5 jours)": any(x in contenu_lower for x in ["2,5 jours", "2.5 jours"]),
            "Décès parent (3 jours)": "3 jours" in contenu_lower and "parent" in contenu_lower,
            "Heures supplémentaires (25%)": "25%" in contenu_lower or "majoration" in contenu_lower,
            "Tables détectées": "[tableau" in contenu_lower
        }
    
    elif "info" in nom_fichier.lower():
        return {
            "Structure entreprise": "novatech" in contenu_lower or "techvision" in contenu_lower,
            "Horaires": "9h00" in contenu_lower or "9h-18h" in contenu_lower,
            "Télétravail": "télétravail" in contenu_lower or "teletravail" in contenu_lower,
            "Tables détectées": "[tableau" in contenu_lower
        }
    
    elif "process" in nom_fichier.lower() or "rh" in nom_fichier.lower():
        return {
            "Démission": "démission" in contenu_lower or "demission" in contenu_lower,
            "Préavis": "préavis" in contenu_lower or "preavis" in contenu_lower,
            "Note de frais": "frais" in contenu_lower,
            "Tables détectées": "[tableau" in contenu_lower
        }
    
    else:
        return {
            "Contenu non vide": len(contenu) > 1000,
            "Tables détectées": "[tableau" in contenu_lower
        }


def afficher_extrait(contenu: str, mots_recherches: list, longueur: int = 500):
    """Affiche un extrait autour des mots recherchés"""
    
    contenu_lower = contenu.lower()
    
    for mot in mots_recherches:
        if mot.lower() in contenu_lower:
            idx = contenu_lower.find(mot.lower())
            debut = max(0, idx - 100)
            fin = min(len(contenu), idx + longueur)
            extrait = contenu[debut:fin]
            print(f"   ...{extrait}...")
            return
    
    # Si aucun mot trouvé, afficher début
    print(f"   {contenu[:500]}...")


if __name__ == "__main__":
    tester_extraction_complete()