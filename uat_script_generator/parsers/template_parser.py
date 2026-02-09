"""
Parser pour le template de sortie Excel

Analyse la structure du template pour reproduire le format exact :
- Colonnes et en-têtes
- Formatage
- Structure des feuilles
"""

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border
from typing import Dict, List, Any
import copy


class TemplateParser:
    """Parser pour le template Excel de sortie"""
    
    def __init__(self, xlsx_path: str):
        """
        Initialise le parser avec le chemin du template
        
        Args:
            xlsx_path: Chemin vers le fichier .xlsx template
        """
        self.wb = openpyxl.load_workbook(xlsx_path)
        self.template_data = {
            'headers': [],
            'column_widths': {},
            'styles': {},
            'sheet_name': None
        }
    
    def parse(self) -> Dict[str, Any]:
        """
        Parse le template et extrait la structure
        
        Returns:
            Dictionnaire contenant la structure du template
        """
        # Utiliser l'onglet actif ou chercher l'onglet principal
        ws = self._find_main_sheet()
        self.template_data['sheet_name'] = ws.title
        
        self._extract_headers(ws)
        self._extract_column_widths(ws)
        self._extract_styles(ws)
        
        return self.template_data
    
    def _find_main_sheet(self):
        """Trouve l'onglet principal contenant les tests"""
        # Chercher un onglet avec "UATC" ou "test" dans le nom
        for sheet_name in self.wb.sheetnames:
            if 'uatc' in sheet_name.lower() or 'test' in sheet_name.lower():
                return self.wb[sheet_name]
        
        # Sinon utiliser l'onglet actif
        return self.wb.active
    
    def _extract_headers(self, ws):
        """Extrait les en-têtes de colonnes (ligne 1)"""
        for col in range(1, ws.max_column + 1):
            header = ws.cell(1, col).value
            if header:
                col_letter = openpyxl.utils.get_column_letter(col)
                self.template_data['headers'].append({
                    'column': col_letter,
                    'index': col,
                    'name': header
                })
            else:
                break
    
    def _extract_column_widths(self, ws):
        """Extrait les largeurs de colonnes"""
        for header in self.template_data['headers']:
            col_letter = header['column']
            width = ws.column_dimensions[col_letter].width
            self.template_data['column_widths'][col_letter] = width
    
    def _extract_styles(self, ws):
        """Extrait les styles de la ligne d'en-tête"""
        for header in self.template_data['headers']:
            col = header['index']
            cell = ws.cell(1, col)
            
            self.template_data['styles'][header['column']] = {
                'font': copy.copy(cell.font),
                'alignment': copy.copy(cell.alignment),
                'fill': copy.copy(cell.fill),
                'border': copy.copy(cell.border)
            }
    
    def get_column_mapping(self) -> Dict[str, str]:
        """
        Retourne un mapping nom de colonne -> lettre
        
        Returns:
            Dictionnaire {nom_colonne: lettre}
        """
        return {header['name']: header['column'] for header in self.template_data['headers']}
    
    def get_column_index(self, column_name: str) -> int:
        """
        Retourne l'index d'une colonne par son nom
        
        Args:
            column_name: Nom de la colonne
            
        Returns:
            Index de la colonne (1-based) ou None
        """
        for header in self.template_data['headers']:
            if header['name'] == column_name:
                return header['index']
        return None
    
    def get_expected_columns(self) -> List[str]:
        """
        Retourne la liste des noms de colonnes attendues
        
        Returns:
            Liste des noms de colonnes
        """
        return [header['name'] for header in self.template_data['headers']]


if __name__ == "__main__":
    # Test du parser
    import sys
    
    if len(sys.argv) > 1:
        parser = TemplateParser(sys.argv[1])
        template_data = parser.parse()
        
        print(f"Feuille principale: {template_data['sheet_name']}")
        print(f"Nombre de colonnes: {len(template_data['headers'])}")
        
        print("\nColonnes:")
        for header in template_data['headers']:
            width = template_data['column_widths'].get(header['column'], 'N/A')
            print(f"  {header['column']}: {header['name']} (largeur: {width})")
