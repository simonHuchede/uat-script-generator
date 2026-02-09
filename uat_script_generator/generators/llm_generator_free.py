"""
Générateur LLM GRATUIT utilisant des modèles open source

Options disponibles :
1. Ollama (local) - GRATUIT, aucun coût
2. Azure OpenAI Sanofi (interne) - Déjà payé par Sanofi
3. Hugging Face Inference API - GRATUIT avec limites
"""

import json
import os
from typing import List, Dict, Any
import requests
from prompts.system_prompt import SYSTEM_PROMPT, get_generation_prompt


class LLMGeneratorFree:
    """Générateur de scripts de test via LLM open source GRATUIT"""
    
    def __init__(self, backend: str = "ollama", model: str = None, api_key: str = None):
        """
        Initialise le générateur LLM gratuit
        
        Args:
            backend: Type de backend ("ollama", "azure_openai", "huggingface")
            model: Modèle à utiliser (dépend du backend)
            api_key: Clé API si nécessaire (Azure, HuggingFace)
        """
        self.backend = backend
        self.api_key = api_key
        
        # Configuration par backend
        if backend == "ollama":
            self.model = model or "llama3.1:8b"  # Gratuit, local
            # Support pour Ollama distant (OpenShift, etc.)
            self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            
        elif backend == "azure_openai":
            self.model = model or "gpt-4o"  # Via tenant Sanofi
            self.api_key = api_key or os.getenv("AZURE_OPENAI_API_KEY")
            self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
            self.api_version = "2024-02-15-preview"
            
        elif backend == "huggingface":
            self.model = model or "meta-llama/Llama-3.1-8B-Instruct"  # Gratuit
            self.api_key = api_key or os.getenv("HUGGINGFACE_API_KEY")
            self.base_url = "https://api-inference.huggingface.co/models"
            
        else:
            raise ValueError(f"Backend non supporté : {backend}")
    
    def generate_tests(self, spec_text: str, activities: List[Dict[str, Any]], 
                       batch_size: int = 20) -> List[Dict[str, Any]]:
        """
        Génère les scripts de test pour toutes les activités
        
        Args:
            spec_text: Texte complet de la spécification fonctionnelle
            activities: Liste des activités à tester
            batch_size: Nombre d'activités à traiter par lot
            
        Returns:
            Liste des tests générés
        """
        all_tests = []
        
        # Traiter par lots
        if len(activities) <= batch_size:
            tests = self._generate_single_batch(spec_text, activities)
            all_tests.extend(tests)
        else:
            for i in range(0, len(activities), batch_size):
                batch = activities[i:i + batch_size]
                tests = self._generate_single_batch(spec_text, batch)
                all_tests.extend(tests)
        
        return all_tests
    
    def _generate_single_batch(self, spec_text: str, activities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Génère les tests pour un lot d'activités"""
        user_prompt = get_generation_prompt(spec_text, activities)
        
        if self.backend == "ollama":
            return self._generate_ollama(user_prompt)
        elif self.backend == "azure_openai":
            return self._generate_azure_openai(user_prompt)
        elif self.backend == "huggingface":
            return self._generate_huggingface(user_prompt)
    
    def _generate_ollama(self, user_prompt: str) -> List[Dict[str, Any]]:
        """
        Génération via Ollama (GRATUIT, local)
        Installation : curl -fsSL https://ollama.com/install.sh | sh
        Puis : ollama pull llama3.1:8b
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": f"{SYSTEM_PROMPT}\n\n{user_prompt}",
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 8000
                    }
                },
                timeout=300  # 5 minutes max
            )
            response.raise_for_status()
            
            result = response.json()
            response_text = result.get('response', '')
            
            return self._parse_json_response(response_text)
            
        except Exception as e:
            raise RuntimeError(f"Erreur Ollama : {str(e)}")
    
    def _generate_azure_openai(self, user_prompt: str) -> List[Dict[str, Any]]:
        """
        Génération via Azure OpenAI Sanofi (infrastructure interne, déjà payée)
        """
        if not self.api_key or not self.endpoint:
            raise ValueError("Azure OpenAI nécessite AZURE_OPENAI_API_KEY et AZURE_OPENAI_ENDPOINT")
        
        try:
            url = f"{self.endpoint}/openai/deployments/{self.model}/chat/completions?api-version={self.api_version}"
            
            response = requests.post(
                url,
                headers={
                    "Content-Type": "application/json",
                    "api-key": self.api_key
                },
                json={
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.3,
                    "max_tokens": 16000
                },
                timeout=300
            )
            response.raise_for_status()
            
            result = response.json()
            response_text = result['choices'][0]['message']['content']
            
            return self._parse_json_response(response_text)
            
        except Exception as e:
            raise RuntimeError(f"Erreur Azure OpenAI : {str(e)}")
    
    def _generate_huggingface(self, user_prompt: str) -> List[Dict[str, Any]]:
        """
        Génération via Hugging Face Inference API (GRATUIT avec limites)
        Créer un compte gratuit sur huggingface.co et obtenir un token
        """
        if not self.api_key:
            raise ValueError("Hugging Face nécessite HUGGINGFACE_API_KEY")
        
        try:
            url = f"{self.base_url}/{self.model}"
            
            payload = {
                "inputs": f"{SYSTEM_PROMPT}\n\n{user_prompt}",
                "parameters": {
                    "temperature": 0.3,
                    "max_new_tokens": 8000,
                    "return_full_text": False
                }
            }
            
            response = requests.post(
                url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json=payload,
                timeout=300
            )
            response.raise_for_status()
            
            result = response.json()
            
            # Hugging Face retourne parfois une liste
            if isinstance(result, list) and len(result) > 0:
                response_text = result[0].get('generated_text', '')
            else:
                response_text = result.get('generated_text', '')
            
            return self._parse_json_response(response_text)
            
        except Exception as e:
            raise RuntimeError(f"Erreur Hugging Face : {str(e)}")
    
    def _parse_json_response(self, response_text: str) -> List[Dict[str, Any]]:
        """Parse la réponse JSON du LLM"""
        cleaned_text = response_text.strip()
        
        # Retirer les balises markdown si présentes
        if cleaned_text.startswith("```json"):
            cleaned_text = cleaned_text[7:]
        if cleaned_text.startswith("```"):
            cleaned_text = cleaned_text[3:]
        if cleaned_text.endswith("```"):
            cleaned_text = cleaned_text[:-3]
        
        cleaned_text = cleaned_text.strip()
        
        try:
            data = json.loads(cleaned_text)
            
            if isinstance(data, dict) and 'tests' in data:
                return data['tests']
            elif isinstance(data, list):
                return data
            else:
                raise ValueError("Format de réponse JSON inattendu")
                
        except json.JSONDecodeError as e:
            raise ValueError(f"Impossible de parser le JSON : {str(e)}\nRéponse reçue : {cleaned_text[:500]}")


if __name__ == "__main__":
    # Test des différents backends
    import sys
    
    if len(sys.argv) > 1:
        backend = sys.argv[1]  # ollama, azure_openai, ou huggingface
        
        spec_text = """
        ## BO Superviseur (Étape 4)
        
        Cette étape permet d'initialiser les paramètres du batch.
        L'opérateur doit :
        - Vérifier les références SOP
        - Initialiser les compteurs à zéro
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
        
        print(f"\n🧪 Test du backend : {backend}\n")
        
        generator = LLMGeneratorFree(backend=backend)
        tests = generator.generate_tests(spec_text, activities)
        
        print(json.dumps(tests, indent=2, ensure_ascii=False))
