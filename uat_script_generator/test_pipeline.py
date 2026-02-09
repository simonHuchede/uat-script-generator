#!/usr/bin/env python3
"""
Script de test end-to-end pour valider le pipeline complet

Usage:
  python test_pipeline.py --spec path/to/spec.docx --scenario path/to/scenario.xlsx --output /tmp/output.xlsx
"""

import argparse
import sys
from pathlib import Path

# Ajouter le répertoire parent au PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent))

from parsers import SpecificationParser, ScenarioParser
from generators import LLMGenerator, ExcelGenerator
import os


def test_pipeline(spec_path, scenario_path, output_path, api_key=None, limit=5):
    """
    Teste le pipeline complet avec un nombre limité d'activités
    
    Args:
        spec_path: Chemin vers la spécification .docx
        scenario_path: Chemin vers le scénario .xlsx
        output_path: Chemin vers le fichier Excel de sortie
        api_key: Clé API Anthropic (optionnel si dans env)
        limit: Nombre d'activités à traiter (pour test rapide)
    """
    print("🧪 Test du pipeline de génération UAT\n")
    
    # 1. Parser la spécification
    print(f"📖 Parsing de la spécification : {spec_path}")
    spec_parser = SpecificationParser(spec_path)
    spec_data = spec_parser.parse()
    spec_text = spec_parser.get_full_text()
    
    print(f"   ✅ {len(spec_data['sections'])} sections")
    print(f"   ✅ {len(spec_data['steps'])} étapes identifiées\n")
    
    # 2. Parser le scénario
    print(f"📊 Parsing du scénario : {scenario_path}")
    scenario_parser = ScenarioParser(scenario_path)
    scenario_data = scenario_parser.parse()
    activities = scenario_data['activities']
    
    print(f"   ✅ {len(activities)} activités totales")
    
    # Limiter pour le test
    if limit:
        activities = activities[:limit]
        print(f"   ⚠️  Limitation à {limit} activités pour le test\n")
    
    # Afficher les activités à traiter
    print("📝 Activités à traiter :")
    for act in activities:
        print(f"   - Étape {act.get('ID')}: {act.get('Nom')} ({act.get('BO')})")
    print()
    
    # 3. Générer via LLM
    if not api_key:
        api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not api_key:
        print("❌ Erreur: Clé API Anthropic non fournie")
        print("   Définir la variable ANTHROPIC_API_KEY ou passer --api-key")
        return False
    
    print("🤖 Génération des tests via Claude API...")
    llm_generator = LLMGenerator(api_key=api_key)
    
    try:
        tests = llm_generator.generate_tests(spec_text, activities, batch_size=10)
        print(f"   ✅ {len(tests)} tests générés\n")
        
        # Afficher un échantillon
        print("👁️  Aperçu des tests générés :")
        for i, test in enumerate(tests[:3], 1):
            print(f"\n   Test {i}:")
            print(f"     - BO: {test.get('sous_ensemble')}")
            print(f"     - Étape: {test.get('numero_etape')}")
            print(f"     - Nom: {test.get('nom')}")
            print(f"     - Instruction: {test.get('instruction')[:80]}...")
        
        if len(tests) > 3:
            print(f"\n   ... et {len(tests) - 3} autres tests")
        print()
        
    except Exception as e:
        print(f"❌ Erreur lors de la génération : {str(e)}")
        return False
    
    # 4. Générer le fichier Excel
    print(f"📝 Génération du fichier Excel : {output_path}")
    excel_generator = ExcelGenerator()
    
    try:
        excel_generator.create_from_scratch(tests, output_path)
        stats = excel_generator.add_summary_stats(tests)
        
        print(f"   ✅ Fichier créé avec succès")
        print(f"   📊 Statistiques :")
        print(f"      - Total tests: {stats['total_tests']}")
        print(f"      - Tests par BO: {stats['tests_by_bo']}")
        print()
        
    except Exception as e:
        print(f"❌ Erreur lors de la génération Excel : {str(e)}")
        return False
    
    print("🎉 Test réussi ! Pipeline complet validé.\n")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test du pipeline de génération UAT")
    parser.add_argument("--spec", required=True, help="Chemin vers la spécification .docx")
    parser.add_argument("--scenario", required=True, help="Chemin vers le scénario .xlsx")
    parser.add_argument("--output", required=True, help="Chemin vers le fichier Excel de sortie")
    parser.add_argument("--api-key", help="Clé API Anthropic (sinon via env)")
    parser.add_argument("--limit", type=int, default=5, help="Nombre d'activités à traiter (défaut: 5)")
    
    args = parser.parse_args()
    
    success = test_pipeline(
        spec_path=args.spec,
        scenario_path=args.scenario,
        output_path=args.output,
        api_key=args.api_key,
        limit=args.limit
    )
    
    sys.exit(0 if success else 1)
