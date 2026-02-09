# UAT Script Generator

Application Streamlit pour générer automatiquement des scripts de test UAT (User Acceptance Testing) au format Excel pour les systèmes MES (Manufacturing Execution System) dans l'industrie pharmaceutique.

## 📋 Vue d'ensemble

Cette application automatise la création de scripts de test détaillés à partir de :
- **Spécifications fonctionnelles GMBR** (.docx) : Document décrivant le comportement attendu du système
- **Scénarios UATC** (.xlsx) : Liste des activités à tester
- **Template Excel** (.xlsx - optionnel) : Format de sortie attendu

L'application utilise un **LLM (Large Language Model)** pour générer intelligemment les instructions de test et les résultats attendus conformes aux standards GxP.

### 🆓 Options LLM disponibles

| Option | Coût | Recommandation |
|--------|------|----------------|
| **Azure OpenAI (Sanofi)** | Gratuit (payé par Sanofi) | ⭐ **RECOMMANDÉ** si accès disponible |
| **Ollama (Local)** | 100% Gratuit | ⭐ **RECOMMANDÉ** pour usage gratuit illimité |
| **Hugging Face** | Gratuit (avec limites) | Pour tests/développement |
| Claude API (Anthropic) | Payant (~$0.01/activité) | Si budget disponible |

👉 **Voir [FREE_LLM_GUIDE.md](FREE_LLM_GUIDE.md) pour le guide complet des options gratuites**

## 🏗️ Architecture

```
uat_script_generator/
├── app.py                      # Interface Streamlit principale
├── parsers/                    # Parsers pour les documents d'entrée
│   ├── spec_parser.py          # Parser des spécifications .docx
│   ├── scenario_parser.py      # Parser des scénarios .xlsx
│   └── template_parser.py      # Parser du template .xlsx
├── generators/                 # Générateurs de contenu
│   ├── llm_generator.py        # Génération via Claude API
│   └── excel_generator.py      # Export au format Excel
├── prompts/                    # Prompts système pour Claude
│   └── system_prompt.py        # Instructions pour le LLM
└── utils/                      # Utilitaires
    └── validators.py           # Validation des données
```

## 🚀 Installation

### Prérequis

- Python 3.9+
- Clé API Anthropic (Claude)

### Installation locale

```bash
# Cloner le repo
git clone <repo_url>
cd uat_script_generator

# Installer les dépendances
pip install -r requirements.txt

# Définir la clé API (optionnel si fournie via l'interface)
export ANTHROPIC_API_KEY="your-api-key-here"

# Lancer l'application
streamlit run app.py
```

L'application sera accessible à l'adresse : http://localhost:8501

## 📖 Utilisation

### 1. Charger les documents

- **Spécification Fonctionnelle** : Document .docx contenant la description détaillée du GMBR
- **Scénario UATC** : Fichier .xlsx avec l'onglet "activités" listant les étapes à tester
- **Template Excel** (optionnel) : Fichier .xlsx avec le format de sortie souhaité

### 2. Configurer les options

Dans la sidebar :
- **Clé API Anthropic** : Votre clé API (ou via variable d'environnement)
- **Taille des lots** : Nombre d'activités traitées par lot (recommandé : 20)
- **Utiliser le template** : Cocher pour baser la sortie sur le template uploadé

### 3. Générer les tests

Cliquer sur "Générer les scripts de test" et attendre :
1. Analyse des documents
2. Génération des tests via Claude API
3. Création du fichier Excel

### 4. Télécharger le résultat

Le fichier Excel généré contient :
- Toutes les colonnes du format UATC (Sous ensemble, N° Etape, Séquençage, etc.)
- Un test par activité (ou plusieurs si l'activité est complexe)
- Instructions détaillées et résultats attendus

## 📊 Format de sortie

Le fichier Excel généré contient les colonnes suivantes :

| Colonne | Description |
|---------|-------------|
| Sous ensemble | Nom du BO testé (ex: "BO Superviseur") |
| N° Etape | Numéro de l'étape dans le GMBR |
| Séquençage | Numéro de séquence du test |
| Nom | Nom de l'activité |
| Instruction | Instructions détaillées pour l'opérateur |
| Résultat attendu | Résultat attendu après exécution |
| Capture | Type de capture requise |
| Résultats obtenus | (vide - rempli lors de l'exécution) |
| Conclusion | (vide - rempli lors de l'exécution) |
| ... | Autres colonnes selon le template |

## 🔧 Configuration avancée

### Variables d'environnement

```bash
export ANTHROPIC_API_KEY="your-api-key"  # Clé API Claude
```

### Personnalisation des prompts

Les prompts système se trouvent dans `prompts/system_prompt.py` et peuvent être modifiés pour :
- Ajuster le style de génération
- Modifier les règles de formatage
- Ajouter des vérifications spécifiques

### Taille des lots

Pour de gros scénarios (>50 activités), ajuster la taille des lots :
- Valeur faible (10-15) : Traitement plus précis mais plus lent
- Valeur moyenne (20-30) : Bon équilibre (recommandé)
- Valeur élevée (40-50) : Plus rapide mais risque de timeouts

## 🐳 Déploiement Docker

```bash
# Construire l'image
docker build -t uat-script-generator .

# Lancer le container
docker run -p 8501:8501 \
  -e ANTHROPIC_API_KEY="your-api-key" \
  uat-script-generator
```

## 📝 Exemples

### Exemple de documents d'entrée

**Spécification GMBR** (extrait) :
```
## BO Superviseur (Étape 4)

Cette étape permet d'initialiser les paramètres du batch.
L'opérateur doit :
- Vérifier les références SOP
- Initialiser les compteurs à zéro
- Valider les paramètres de production
```

**Scénario UATC** (extrait) :
| ID | Nom | BO | TYPE |
|----|-----|-----|------|
| 4 | Initialisation paramètres | Superviseur | BF |

### Exemple de sortie générée

| Sous ensemble | N° Etape | Séquençage | Nom | Instruction | Résultat attendu |
|---------------|----------|------------|-----|-------------|------------------|
| BO Superviseur | 4 | 1 | Initialisation paramètres | Vérifier que les références et hyperliens des SOP sont conformes | Les références SOP correspondent à la spec |
| BO Superviseur | 4 | 2 | Initialisation paramètres | Vérifier que tous les compteurs sont à zéro | Tous les compteurs affichent 0 |

## ⚠️ Limitations

- Nécessite une connexion internet pour l'API Claude
- Traitement séquentiel (peut être long pour >100 activités)
- Coût API proportionnel au nombre d'activités

## 🛠️ Développement

### Structure du code

- **Parsers** : Extraction des données depuis les documents
- **Generators** : Génération du contenu (LLM + Excel)
- **Prompts** : Instructions système pour Claude
- **App** : Interface utilisateur Streamlit

### Tests

```bash
# Tester le parser de spécification
python parsers/spec_parser.py path/to/spec.docx

# Tester le parser de scénario
python parsers/scenario_parser.py path/to/scenario.xlsx

# Tester le générateur Excel
python generators/excel_generator.py test
```

## 📄 Licence

Propriété Sanofi - Usage interne uniquement

## 👥 Contributeurs

- Équipe MES Validation Sanofi

## 📞 Support

Pour toute question ou problème, contacter l'équipe MES Validation.
