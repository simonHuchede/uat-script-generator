"""
Générateur LLM pour la création de scripts de test

Utilise l'API Claude (Anthropic) pour générer les instructions
et résultats attendus des tests UAT
"""

import json
import os
from typing import List, Dict, Any
import anthropic
from prompts.system_prompt import SYSTEM_PROMPT, get_generation_prompt, get_batch_generation_prompt


class LLMGenerator:
    """Générateur de scripts de test via Claude API"""
    
    def __init__(self, api_key: str = None, model: str = "claude-sonnet-4-20250514"):
        """
        Initialise le générateur LLM
        
        Args:
            api_key: Clé API Anthropic (ou via variable d'environnement)
            model: Modèle Claude à utiliser
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("Clé API Anthropic non fournie")
        
        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model
    
    def generate_tests(self, spec_text: str, activities: List[Dict[str, Any]], 
                       batch_size: int = 20) -> List[Dict[str, Any]]:
        """
        Génère les scripts de test pour toutes les activités
        
        Args:
            spec_text: Texte complet de la spécification fonctionnelle
            activities: Liste des activités à tester
            batch_size: Nombre d'activités à traiter par lot (pour éviter les timeouts)
            
        Returns:
            Liste des tests générés
        """
        all_tests = []
        
        # Traiter par lots si trop d'activités
        if len(activities) <= batch_size:
            # Traitement en une seule fois
            tests = self._generate_single_batch(spec_text, activities)
            all_tests.extend(tests)
        else:
            # Traitement par lots
            for i in range(0, len(activities), batch_size):
                batch = activities[i:i + batch_size]
                context = {'last_sequence': len(all_tests)} if all_tests else None
                
                tests = self._generate_batch(spec_text, batch, context)
                all_tests.extend(tests)
        
        return all_tests
    
    def _generate_single_batch(self, spec_text: str, activities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Génère les tests pour un lot complet en une seule requête"""
        user_prompt = get_generation_prompt(spec_text, activities)
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=16000,
                temperature=0.3,  # Température basse pour cohérence
                system=SYSTEM_PROMPT,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )
            
            # Extraire le JSON de la réponse
            response_text = response.content[0].text
            tests = self._parse_json_response(response_text)
            
            return tests
            
        except Exception as e:
            raise RuntimeError(f"Erreur lors de la génération : {str(e)}")
    
    def _generate_batch(self, spec_text: str, activities_batch: List[Dict[str, Any]], 
                       context: Dict = None) -> List[Dict[str, Any]]:
        """Génère les tests pour un lot partiel"""
        user_prompt = get_batch_generation_prompt(spec_text, activities_batch, context)
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=16000,
                temperature=0.3,
                system=SYSTEM_PROMPT,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )
            
            response_text = response.content[0].text
            tests = self._parse_json_response(response_text)
            
            return tests
            
        except Exception as e:
            raise RuntimeError(f"Erreur lors de la génération du lot : {str(e)}")
    
    def _parse_json_response(self, response_text: str) -> List[Dict[str, Any]]:
        """
        Parse la réponse JSON de Claude
        
        Args:
            response_text: Texte de la réponse contenant le JSON
            
        Returns:
            Liste des tests extraits
        """
        # Nettoyer la réponse (retirer les backticks markdown si présents)
        cleaned_text = response_text.strip()
        
        if cleaned_text.startswith("```json"):
            cleaned_text = cleaned_text[7:]
        if cleaned_text.startswith("```"):
            cleaned_text = cleaned_text[3:]
        if cleaned_text.endswith("```"):
            cleaned_text = cleaned_text[:-3]
        
        cleaned_text = cleaned_text.strip()
        
        try:
            data = json.loads(cleaned_text)
            
            # Extraire la liste des tests
            if isinstance(data, dict) and 'tests' in data:
                return data['tests']
            elif isinstance(data, list):
                return data
            else:
                raise ValueError("Format de réponse JSON inattendu")
                
        except json.JSONDecodeError as e:
            raise ValueError(f"Impossible de parser le JSON : {str(e)}\nRéponse reçue : {cleaned_text[:500]}")
    
    def refine_test(self, test: Dict[str, Any], spec_context: str) -> Dict[str, Any]:
        """
        Raffine un test individuel si nécessaire
        
        Args:
            test: Test à raffiner
            spec_context: Contexte de spécification pertinent
            
        Returns:
            Test raffiné
        """
        refine_prompt = f"""Voici un test généré :

{json.dumps(test, indent=2, ensure_ascii=False)}

Contexte de la spécification :
{spec_context}

Le test est-il complet et précis ? Si non, améliore-le.
Retourne le test au format JSON (même structure).
"""
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                temperature=0.2,
                system=SYSTEM_PROMPT,
                messages=[
                    {"role": "user", "content": refine_prompt}
                ]
            )
            
            response_text = response.content[0].text
            refined_tests = self._parse_json_response(response_text)
            
            return refined_tests[0] if refined_tests else test
            
        except Exception as e:
            # En cas d'erreur, retourner le test original
            print(f"Avertissement : impossible de raffiner le test : {str(e)}")
            return test


if __name__ == "__main__":
    # Test basique du générateur
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # Test avec une activité fictive
        spec_text = """
        ## BO Superviseur (Étape 4)
        
        Cette étape permet d'initialiser les paramètres du batch.
        L'opérateur doit :
        - Vérifier les références SOP
        - Initialiser les compteurs à zéro
        - Valider les paramètres de production
        """
        
        activities = [
            {
                'ID': 4,
                'Nom': 'Initialisation paramètres',
                'BO': 'Superviseur',
                'TYPE': 'BF',
                'FONCTIONNEMENT': 'Automatique'
            }
        ]
        
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            print("Erreur : Variable ANTHROPIC_API_KEY non définie")
            sys.exit(1)
        
        generator = LLMGenerator(api_key=api_key)
        tests = generator.generate_tests(spec_text, activities)
        
        print(json.dumps(tests, indent=2, ensure_ascii=False))
