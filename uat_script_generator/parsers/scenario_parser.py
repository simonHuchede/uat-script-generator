"""
Parser pour les scénarios UATC (.xlsx)

Extrait les activités à tester depuis l'onglet "activités" :
- ID et nom de chaque activité
- Type d'activité (BF, saisie manuelle, etc.)
- BO concerné
"""

import openpyxl
from typing import Dict, List, Any


class ScenarioParser:
    """Parser pour les fichiers de scénarios UATC"""
    
    def __init__(self, xlsx_path: str):
        """
        Initialise le parser avec le chemin du fichier Excel
        
        Args:
            xlsx_path: Chemin vers le fichier .xlsx des scénarios
        """
        self.wb = openpyxl.load_workbook(xlsx_path, data_only=True)
        self.scenario_data = {
            'activities': [],
            'sheets': {}
        }
    
    def parse(self) -> Dict[str, Any]:
        """
        Parse le fichier complet et retourne les données structurées
        
        Returns:
            Dictionnaire contenant toutes les activités et données
        """
        self._parse_activities()
        self._parse_additional_sheets()
        
        return self.scenario_data
    
    def _parse_activities(self):
        """Parse l'onglet 'activités' principal"""
        if 'activités' not in self.wb.sheetnames:
            # Chercher un onglet similaire
            for sheet_name in self.wb.sheetnames:
                if 'activit' in sheet_name.lower():
                    ws = self.wb[sheet_name]
                    break
            else:
                raise ValueError("Onglet 'activités' introuvable dans le fichier Excel")
        else:
            ws = self.wb['activités']
        
        # Lire les en-têtes (ligne 2)
        headers = []
        for col in range(1, ws.max_column + 1):
            header = ws.cell(2, col).value
            if header:
                headers.append(header)
            else:
                break
        
        # Lire les activités (à partir de la ligne 3)
        for row in range(3, ws.max_row + 1):
            activity = {}
            has_data = False
            
            for col_idx, header in enumerate(headers, start=1):
                cell_value = ws.cell(row, col_idx).value
                if cell_value is not None and cell_value != '':
                    activity[header] = cell_value
                    has_data = True
            
            if has_data and 'Nometape' in activity:
                self.scenario_data['activities'].append(activity)
    
    def _parse_additional_sheets(self):
        """Parse les onglets additionnels (plans de signal, etc.)"""
        interesting_sheets = [
            'Résultats AQL', 'Defauts AQL', 'Compteurs cumulés',
            'Plan Géneral', 'VEX', 'Prerequis'
        ]
        
        for sheet_name in self.wb.sheetnames:
            if sheet_name in interesting_sheets:
                ws = self.wb[sheet_name]
                sheet_data = []
                
                # Lire tout le contenu du sheet
                for row in ws.iter_rows(values_only=True):
                    if any(cell is not None and cell != '' for cell in row):
                        sheet_data.append(list(row))
                
                self.scenario_data['sheets'][sheet_name] = sheet_data
    
    def get_activities_by_bo(self, bo_name: str) -> List[Dict[str, Any]]:
        """
        Filtre les activités par BO
        
        Args:
            bo_name: Nom du BO (ex: "Superviseur", "MSA", "QC")
            
        Returns:
            Liste des activités du BO spécifié
        """
        return [
            activity for activity in self.scenario_data['activities']
            if activity.get('BO', '').lower() == bo_name.lower()
        ]
    
    def get_activity_by_id(self, activity_id: int) -> Dict[str, Any]:
        """
        Récupère une activité par son ID
        
        Args:
            activity_id: ID de l'activité
            
        Returns:
            Dictionnaire de l'activité ou None
        """
        for activity in self.scenario_data['activities']:
            if activity.get('ID') == activity_id:
                return activity
        return None
    
    def get_activity_by_name(self, name: str) -> Dict[str, Any]:
        """
        Récupère une activité par son nom (recherche partielle)
        
        Args:
            name: Nom ou partie du nom de l'activité
            
        Returns:
            Première activité correspondante ou None
        """
        for activity in self.scenario_data['activities']:
            if name.lower() in activity.get('Nom', '').lower():
                return activity
        return None
    
    def get_activities_summary(self) -> str:
        """
        Génère un résumé textuel des activités pour le LLM
        
        Returns:
            Résumé formaté des activités
        """
        lines = ["# Liste des activités du scénario UATC\n"]
        
        current_bo = None
        for activity in self.scenario_data['activities']:
            bo = activity.get('BO', 'N/A')
            
            if bo != current_bo:
                lines.append(f"\n## BO: {bo}\n")
                current_bo = bo
            
            activity_id = activity.get('ID', 'N/A')
            name = activity.get('Nom', 'N/A')
            activity_type = activity.get('TYPE', 'N/A')
            fonctionnement = activity.get('FONCTIONNEMENT', 'N/A')
            
            lines.append(
                f"- Étape {activity_id}: {name} "
                f"[Type: {activity_type}, Fonctionnement: {fonctionnement}]"
            )
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Test du parser
    import sys
    
    if len(sys.argv) > 1:
        parser = ScenarioParser(sys.argv[1])
        scenario_data = parser.parse()
        
        print(f"Nombre d'activités: {len(scenario_data['activities'])}")
        print(f"Onglets additionnels: {list(scenario_data['sheets'].keys())}")
        
        print("\nPremières activités:")
        for activity in scenario_data['activities'][:10]:
            print(f"  - {activity.get('ID')}: {activity.get('Nom')} ({activity.get('BO')})")
