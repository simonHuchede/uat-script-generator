"""
Parser pour les spécifications fonctionnelles GMBR (.docx)

Extrait les informations structurées du document de spécification :
- Sections par BO (Superviseur, MSA, QC)
- Étapes avec ID, nom, description
- Activités détaillées
"""

import docx
from typing import Dict, List, Any
import re


class SpecificationParser:
    """Parser pour les documents de spécification fonctionnelle GMBR"""
    
    def __init__(self, docx_path: str):
        """
        Initialise le parser avec le chemin du document
        
        Args:
            docx_path: Chemin vers le fichier .docx de spécification
        """
        self.doc = docx.Document(docx_path)
        self.spec_data = {
            'title': '',
            'sections': [],
            'steps': {},
            'tables': []
        }
    
    def parse(self) -> Dict[str, Any]:
        """
        Parse le document complet et retourne les données structurées
        
        Returns:
            Dictionnaire contenant toutes les informations extraites
        """
        self._extract_title()
        self._extract_sections()
        self._extract_tables()
        self._extract_steps()
        
        return self.spec_data
    
    def _extract_title(self):
        """Extrait le titre du document"""
        for para in self.doc.paragraphs[:10]:
            text = para.text.strip()
            if 'GMBR' in text.upper() and len(text) > 5:
                self.spec_data['title'] = text
                break
    
    def _extract_sections(self):
        """Extrait les sections principales du document"""
        current_section = None
        
        for para in self.doc.paragraphs:
            if para.style and 'Heading' in para.style.name:
                text = para.text.strip()
                level = int(para.style.name.replace('Heading ', '')) if 'Heading' in para.style.name else 0
                
                section = {
                    'title': text,
                    'level': level,
                    'content': []
                }
                self.spec_data['sections'].append(section)
                current_section = section
            elif current_section and para.text.strip():
                current_section['content'].append(para.text.strip())
    
    def _extract_tables(self):
        """Extrait tous les tableaux du document"""
        for i, table in enumerate(self.doc.tables):
            table_data = {
                'index': i,
                'rows': len(table.rows),
                'cols': len(table.columns),
                'data': []
            }
            
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells]
                table_data['data'].append(row_data)
            
            self.spec_data['tables'].append(table_data)
    
    def _extract_steps(self):
        """Extrait les étapes détaillées depuis les sections"""
        # Pattern pour identifier les étapes : "BO XXX (Étape N)" ou "XXX (Étape N)"
        step_pattern = re.compile(r'(?:BO\s+)?(.+?)\s*\((?:Étape|Etape)\s+(\d+)(?:/\d+[a-z]?)?\)', re.IGNORECASE)
        
        for section in self.spec_data['sections']:
            match = step_pattern.search(section['title'])
            if match:
                step_name = match.group(1).strip()
                step_id = match.group(2)
                
                self.spec_data['steps'][step_id] = {
                    'id': step_id,
                    'name': step_name,
                    'title': section['title'],
                    'level': section['level'],
                    'description': ' '.join(section['content']),
                    'content': section['content']
                }
    
    def get_step_by_id(self, step_id: str) -> Dict[str, Any]:
        """
        Récupère les détails d'une étape par son ID
        
        Args:
            step_id: Identifiant de l'étape
            
        Returns:
            Dictionnaire avec les détails de l'étape ou None
        """
        return self.spec_data['steps'].get(str(step_id))
    
    def get_step_by_name(self, step_name: str) -> Dict[str, Any]:
        """
        Récupère les détails d'une étape par son nom
        
        Args:
            step_name: Nom de l'étape
            
        Returns:
            Dictionnaire avec les détails de l'étape ou None
        """
        for step in self.spec_data['steps'].values():
            if step_name.lower() in step['name'].lower():
                return step
        return None
    
    def get_full_text(self) -> str:
        """
        Retourne le texte complet du document pour contexte LLM
        
        Returns:
            Texte complet formaté
        """
        text_parts = []
        text_parts.append(f"# {self.spec_data['title']}\n")
        
        for section in self.spec_data['sections']:
            indent = "  " * (section['level'] - 1)
            text_parts.append(f"\n{indent}## {section['title']}")
            for content in section['content']:
                text_parts.append(f"{indent}{content}")
        
        return "\n".join(text_parts)


if __name__ == "__main__":
    # Test du parser
    import sys
    
    if len(sys.argv) > 1:
        parser = SpecificationParser(sys.argv[1])
        spec_data = parser.parse()
        
        print(f"Titre: {spec_data['title']}")
        print(f"Nombre de sections: {len(spec_data['sections'])}")
        print(f"Nombre d'étapes identifiées: {len(spec_data['steps'])}")
        print(f"Nombre de tableaux: {len(spec_data['tables'])}")
        
        print("\nÉtapes extraites:")
        for step_id, step in sorted(spec_data['steps'].items(), key=lambda x: int(x[0])):
            print(f"  - Étape {step_id}: {step['name']}")
