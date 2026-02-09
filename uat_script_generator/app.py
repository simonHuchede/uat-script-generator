"""
Application Streamlit pour la génération de scripts de test UAT

Interface web pour générer des scripts de test Excel à partir de :
- Spécifications fonctionnelles GMBR (.docx)
- Scénarios UATC (.xlsx)
"""

import streamlit as st
import os
import tempfile
from pathlib import Path

from parsers import SpecificationParser, ScenarioParser, TemplateParser
from generators import LLMGenerator, ExcelGenerator
from generators.llm_generator_free import LLMGeneratorFree


# Configuration de la page
st.set_page_config(
    page_title="UAT Script Generator",
    page_icon="📋",
    layout="wide"
)


def main():
    st.title("📋 Générateur de Scripts de Test UAT")
    st.markdown("""
    Cette application génère automatiquement des scripts de test UAT (User Acceptance Testing) 
    au format Excel à partir de spécifications fonctionnelles GMBR et de scénarios UATC.
    """)
    
    # Sidebar pour la configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Choix du backend LLM
        st.subheader("🤖 Backend LLM")
        
        llm_backend = st.selectbox(
            "Type de modèle",
            options=["claude_api", "ollama", "azure_openai", "huggingface"],
            format_func=lambda x: {
                "claude_api": "Claude API (Anthropic) - PAYANT",
                "ollama": "Ollama (Local) - GRATUIT",
                "azure_openai": "Azure OpenAI (Sanofi) - Interne",
                "huggingface": "Hugging Face - GRATUIT"
            }[x],
            help="Choisir le backend pour la génération de tests"
        )
        
        # Configuration selon le backend
        if llm_backend == "claude_api":
            api_key = st.text_input(
                "Clé API Anthropic",
                type="password",
                help="Clé API pour utiliser Claude (Anthropic)"
            )
            if not api_key:
                api_key = os.getenv("ANTHROPIC_API_KEY")
                
        elif llm_backend == "ollama":
            st.info("💡 Ollama doit être accessible\n\n"
                   "Installation locale :\n"
                   "```bash\n"
                   "curl -fsSL https://ollama.com/install.sh | sh\n"
                   "ollama pull llama3.1:8b\n"
                   "```\n\n"
                   "Ou utiliser Ollama distant (ex: OpenShift)")
            
            ollama_url = st.text_input(
                "URL Ollama",
                value=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
                help="URL du serveur Ollama (local ou distant)"
            )
            if ollama_url:
                os.environ["OLLAMA_BASE_URL"] = ollama_url
            
            api_key = None
            
        elif llm_backend == "azure_openai":
            api_key = st.text_input(
                "Clé API Azure OpenAI",
                type="password",
                help="Clé API pour Azure OpenAI Sanofi"
            )
            if not api_key:
                api_key = os.getenv("AZURE_OPENAI_API_KEY")
            
            endpoint = st.text_input(
                "Endpoint Azure",
                value=os.getenv("AZURE_OPENAI_ENDPOINT", ""),
                help="URL de l'endpoint Azure OpenAI"
            )
            if endpoint:
                os.environ["AZURE_OPENAI_ENDPOINT"] = endpoint
                
        elif llm_backend == "huggingface":
            st.info("💡 Hugging Face gratuit avec limites\n\n"
                   "Créer un compte sur huggingface.co\n"
                   "et obtenir un token gratuit")
            api_key = st.text_input(
                "Token Hugging Face",
                type="password",
                help="Token d'accès Hugging Face"
            )
            if not api_key:
                api_key = os.getenv("HUGGINGFACE_API_KEY")
        
        # Options de génération
        st.subheader("Options de génération")
        
        batch_size = st.number_input(
            "Taille des lots",
            min_value=5,
            max_value=50,
            value=20,
            help="Nombre d'activités à traiter par lot (recommandé: 20)"
        )
        
        use_template = st.checkbox(
            "Utiliser le template Excel",
            value=True,
            help="Utiliser le template uploadé comme base (sinon création from scratch)"
        )
    
    # Zone de upload des fichiers
    st.header("📁 Étape 1 : Charger les documents")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("Spécification Fonctionnelle")
        spec_file = st.file_uploader(
            "Spécification GMBR (.docx)",
            type=['docx'],
            help="Document Word avec la spécification fonctionnelle du GMBR"
        )
    
    with col2:
        st.subheader("Scénario UATC")
        scenario_file = st.file_uploader(
            "Scénario de test (.xlsx)",
            type=['xlsx'],
            help="Fichier Excel contenant les activités à tester (onglet 'activités')"
        )
    
    with col3:
        st.subheader("Template de sortie")
        template_file = st.file_uploader(
            "Template Excel (.xlsx)",
            type=['xlsx'],
            help="Template Excel avec le format attendu pour les tests"
        )
    
    # Vérifier que tous les fichiers sont chargés
    if not all([spec_file, scenario_file]):
        st.warning("⚠️ Veuillez charger au minimum la spécification fonctionnelle et le scénario UATC.")
        return
    
    # Si template non fourni et option activée
    if use_template and not template_file:
        st.warning("⚠️ Option 'Utiliser le template Excel' activée mais aucun template fourni.")
        return
    
    # Bouton de génération
    st.header("🚀 Étape 2 : Générer les scripts de test")
    
    if st.button("Générer les scripts de test", type="primary", use_container_width=True):
        
        # Vérifier les prérequis selon le backend
        if llm_backend == "claude_api" and not api_key:
            st.error("❌ Clé API Anthropic manquante pour Claude API.")
            return
        
        if llm_backend == "azure_openai" and (not api_key or not os.getenv("AZURE_OPENAI_ENDPOINT")):
            st.error("❌ Configuration Azure OpenAI incomplète (clé API + endpoint requis).")
            return
        
        if llm_backend == "huggingface" and not api_key:
            st.error("❌ Token Hugging Face manquant.")
            return
        
        try:
            # Créer des fichiers temporaires pour le traitement
            with tempfile.TemporaryDirectory() as tmpdir:
                tmpdir = Path(tmpdir)
                
                # Sauvegarder les fichiers uploadés
                spec_path = tmpdir / "spec.docx"
                scenario_path = tmpdir / "scenario.xlsx"
                
                with open(spec_path, 'wb') as f:
                    f.write(spec_file.getbuffer())
                
                with open(scenario_path, 'wb') as f:
                    f.write(scenario_file.getbuffer())
                
                template_path = None
                if template_file:
                    template_path = tmpdir / "template.xlsx"
                    with open(template_path, 'wb') as f:
                        f.write(template_file.getbuffer())
                
                # Étape 1 : Parser les documents
                with st.spinner("📖 Analyse de la spécification fonctionnelle..."):
                    spec_parser = SpecificationParser(str(spec_path))
                    spec_data = spec_parser.parse()
                    spec_text = spec_parser.get_full_text()
                    
                    st.success(f"✅ Spécification analysée : {len(spec_data['steps'])} étapes identifiées")
                
                with st.spinner("📊 Analyse du scénario UATC..."):
                    scenario_parser = ScenarioParser(str(scenario_path))
                    scenario_data = scenario_parser.parse()
                    activities = scenario_data['activities']
                    
                    st.success(f"✅ Scénario analysé : {len(activities)} activités à tester")
                
                # Étape 2 : Générer les tests via LLM
                with st.spinner("🤖 Génération des tests via LLM (cela peut prendre quelques minutes)..."):
                    
                    if llm_backend == "claude_api":
                        if not api_key:
                            st.error("❌ Clé API Anthropic manquante.")
                            return
                        llm_generator = LLMGenerator(api_key=api_key)
                    else:
                        llm_generator = LLMGeneratorFree(backend=llm_backend, api_key=api_key)
                    
                    tests = llm_generator.generate_tests(spec_text, activities, batch_size=batch_size)
                    
                    st.success(f"✅ {len(tests)} tests générés")
                
                # Afficher un aperçu
                with st.expander("👁️ Aperçu des tests générés", expanded=True):
                    st.dataframe(
                        tests[:10],  # Afficher les 10 premiers
                        use_container_width=True
                    )
                    if len(tests) > 10:
                        st.info(f"Affichage des 10 premiers tests sur {len(tests)} total")
                
                # Étape 3 : Générer le fichier Excel
                with st.spinner("📝 Génération du fichier Excel..."):
                    output_path = tmpdir / "tests_uatc_generated.xlsx"
                    
                    excel_generator = ExcelGenerator(template_path=str(template_path) if template_path else None)
                    
                    if use_template and template_path:
                        excel_generator.create_from_template(tests, str(output_path))
                    else:
                        excel_generator.create_from_scratch(tests, str(output_path))
                    
                    # Statistiques
                    stats = excel_generator.add_summary_stats(tests)
                    
                    st.success("✅ Fichier Excel généré")
                
                # Afficher les statistiques
                st.header("📊 Statistiques")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Total de tests générés", stats['total_tests'])
                    
                    st.subheader("Tests par BO")
                    for bo, count in sorted(stats['tests_by_bo'].items()):
                        st.text(f"• {bo}: {count} tests")
                
                with col2:
                    st.subheader("Tests par étape")
                    for step, count in sorted(stats['tests_by_step'].items(), key=lambda x: int(x[0]) if str(x[0]).isdigit() else 0):
                        st.text(f"• Étape {step}: {count} tests")
                
                # Téléchargement du fichier
                st.header("💾 Télécharger le résultat")
                
                with open(output_path, 'rb') as f:
                    st.download_button(
                        label="📥 Télécharger le fichier Excel",
                        data=f,
                        file_name="tests_uatc_generated.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                
                st.success("🎉 Génération terminée avec succès !")
                
        except Exception as e:
            st.error(f"❌ Erreur lors de la génération : {str(e)}")
            with st.expander("Détails de l'erreur"):
                st.exception(e)


if __name__ == "__main__":
    main()
