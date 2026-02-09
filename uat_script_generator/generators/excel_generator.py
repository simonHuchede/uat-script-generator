"""
Générateur Excel pour les scripts de test UAT

Crée le fichier Excel final au format attendu avec tous les tests générés
"""

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from typing import List, Dict, Any
import copy


class ExcelGenerator:
    """Générateur de fichiers Excel pour scripts de test"""
    
    def __init__(self, template_path: str = None):
        """
        Initialise le générateur
        
        Args:
            template_path: Chemin vers le template Excel (optionnel)
        """
        self.template_path = template_path
        self.wb = None
        self.ws = None
        
    def create_from_template(self, tests: List[Dict[str, Any]], output_path: str):
        """
        Crée le fichier Excel en utilisant le template comme base
        
        Args:
            tests: Liste des tests générés
            output_path: Chemin du fichier de sortie
        """
        if self.template_path:
            # Charger le template
            self.wb = openpyxl.load_workbook(self.template_path)
            self.ws = self._find_main_sheet()
            
            # Supprimer les lignes de données existantes (garder les en-têtes)
            self._clear_data_rows()
        else:
            # Créer un nouveau classeur
            self.wb = openpyxl.Workbook()
            self.ws = self.wb.active
            self.ws.title = "Tests UAT"
            self._create_headers()
        
        # Ajouter les tests
        self._add_tests(tests)
        
        # Sauvegarder
        self.wb.save(output_path)
    
    def create_from_scratch(self, tests: List[Dict[str, Any]], output_path: str):
        """
        Crée le fichier Excel sans template (structure manuelle)
        
        Args:
            tests: Liste des tests générés
            output_path: Chemin du fichier de sortie
        """
        self.wb = openpyxl.Workbook()
        self.ws = self.wb.active
        self.ws.title = "UATC Tests"
        
        # Créer les en-têtes
        self._create_headers()
        
        # Ajouter les tests
        self._add_tests(tests)
        
        # Appliquer le formatage
        self._apply_formatting()
        
        # Sauvegarder
        self.wb.save(output_path)
    
    def _find_main_sheet(self):
        """Trouve l'onglet principal du template"""
        for sheet_name in self.wb.sheetnames:
            if 'uatc' in sheet_name.lower() or 'test' in sheet_name.lower():
                return self.wb[sheet_name]
        return self.wb.active
    
    def _clear_data_rows(self):
        """Supprime les lignes de données du template (garde les en-têtes)"""
        # Supprimer toutes les lignes après la ligne 1 (en-têtes)
        if self.ws.max_row > 1:
            self.ws.delete_rows(2, self.ws.max_row - 1)
    
    def _create_headers(self):
        """Crée la ligne d'en-têtes"""
        headers = [
            'Sous ensemble',
            'N° Etape',
            'Séquençage',
            'Nom',
            'Instruction',
            'Résultat attendu',
            'Capture',
            'Résultats obtenus/ Preuve de test',
            'Conclusion\n(indiquer X dans la case correspondante)',
            'Anomalie',
            'Commentaires',
            'Initiales',
            'Date'
        ]
        
        for col_idx, header in enumerate(headers, start=1):
            cell = self.ws.cell(1, col_idx, value=header)
            # Style des en-têtes
            cell.font = Font(bold=True, size=11)
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.fill = PatternFill(start_color='D3D3D3', end_color='D3D3D3', fill_type='solid')
    
    def _add_tests(self, tests: List[Dict[str, Any]]):
        """
        Ajoute les tests au fichier Excel
        
        Args:
            tests: Liste des tests à ajouter
        """
        current_row = 2  # Commencer après les en-têtes
        
        for test in tests:
            # Colonnes A à G (données principales)
            self.ws.cell(current_row, 1, value=test.get('sous_ensemble', ''))
            self.ws.cell(current_row, 2, value=test.get('numero_etape', ''))
            self.ws.cell(current_row, 3, value=test.get('sequencage', ''))
            self.ws.cell(current_row, 4, value=test.get('nom', ''))
            self.ws.cell(current_row, 5, value=test.get('instruction', ''))
            self.ws.cell(current_row, 6, value=test.get('resultat_attendu', ''))
            self.ws.cell(current_row, 7, value=test.get('capture', 'Complet'))
            
            # Colonnes H à M (vides pour exécution)
            for col in range(8, 14):
                self.ws.cell(current_row, col, value='')
            
            # Appliquer l'alignement
            for col in range(1, 14):
                cell = self.ws.cell(current_row, col)
                cell.alignment = Alignment(vertical='top', wrap_text=True)
            
            current_row += 1
    
    def _apply_formatting(self):
        """Applique le formatage aux colonnes"""
        # Largeurs de colonnes
        column_widths = {
            'A': 25,  # Sous ensemble
            'B': 10,  # N° Etape
            'C': 12,  # Séquençage
            'D': 30,  # Nom
            'E': 50,  # Instruction
            'F': 50,  # Résultat attendu
            'G': 12,  # Capture
            'H': 30,  # Résultats obtenus
            'I': 15,  # Conclusion
            'J': 15,  # Anomalie
            'K': 30,  # Commentaires
            'L': 12,  # Initiales
            'M': 12   # Date
        }
        
        for col_letter, width in column_widths.items():
            self.ws.column_dimensions[col_letter].width = width
        
        # Hauteur de ligne pour les en-têtes
        self.ws.row_dimensions[1].height = 40
    
    def add_prerequisite_section(self, prerequisite_text: str):
        """
        Ajoute une section de prérequis au début du fichier
        
        Args:
            prerequisite_text: Texte des prérequis
        """
        # Insérer une ligne au début (avant les en-têtes)
        self.ws.insert_rows(1)
        
        # Fusionner les cellules pour le prérequis
        self.ws.merge_cells('A1:M1')
        cell = self.ws.cell(1, 1, value=prerequisite_text)
        cell.font = Font(bold=True, size=10, italic=True)
        cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        cell.fill = PatternFill(start_color='FFFFE0', end_color='FFFFE0', fill_type='solid')
        
        self.ws.row_dimensions[1].height = 60
    
    def add_summary_stats(self, tests: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Calcule et retourne des statistiques sur les tests
        
        Args:
            tests: Liste des tests
            
        Returns:
            Dictionnaire avec les statistiques
        """
        stats = {
            'total_tests': len(tests),
            'tests_by_bo': {},
            'tests_by_step': {}
        }
        
        for test in tests:
            bo = test.get('sous_ensemble', 'Unknown')
            step = test.get('numero_etape', 0)
            
            stats['tests_by_bo'][bo] = stats['tests_by_bo'].get(bo, 0) + 1
            stats['tests_by_step'][step] = stats['tests_by_step'].get(step, 0) + 1
        
        return stats


if __name__ == "__main__":
    # Test du générateur
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # Tests factices
        tests = [
            {
                'sous_ensemble': 'BO Superviseur',
                'numero_etape': 1,
                'sequencage': 1,
                'nom': 'Initialisation paramètres',
                'instruction': 'Vérifier que les références SOP sont conformes.',
                'resultat_attendu': 'Les références SOP sont affichées correctement.',
                'capture': 'Complet'
            },
            {
                'sous_ensemble': 'BO Superviseur',
                'numero_etape': 1,
                'sequencage': 2,
                'nom': 'Initialisation paramètres',
                'instruction': 'Vérifier que les compteurs sont à zéro.',
                'resultat_attendu': 'Tous les compteurs affichent 0.',
                'capture': 'Complet'
            }
        ]
        
        generator = ExcelGenerator()
        generator.create_from_scratch(tests, '/tmp/test_output.xlsx')
        print("Fichier de test créé : /tmp/test_output.xlsx")
        
        stats = generator.add_summary_stats(tests)
        print(f"\nStatistiques :")
        print(f"Total tests: {stats['total_tests']}")
        print(f"Tests par BO: {stats['tests_by_bo']}")
