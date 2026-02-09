# 📦 LIVRAISON FINALE - UAT Script Generator

## ✅ Ce qui a été livré

### 1️⃣ Application complète et fonctionnelle

📁 **uat_script_generator.tar.gz** (20 KB)

Contient :
- Application Streamlit complète avec interface utilisateur
- 4 backends LLM : **2 GRATUITS + 2 payants**
- Parsers pour documents .docx et .xlsx
- Générateur Excel avec formatage Sanofi
- Tests validés avec vos documents réels
- Dockerfile pour déploiement
- Documentation complète

---

## 🆓 SOLUTIONS GRATUITES DISPONIBLES

### ✅ Option 1 : Azure OpenAI Sanofi (RECOMMANDÉ)

**Gratuit pour vous** - Déjà payé par l'infrastructure Sanofi

```bash
# Configuration
export AZURE_OPENAI_API_KEY="votre-clé"
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/"

# Utilisation
streamlit run app.py
# → Sélectionner "Azure OpenAI (Sanofi)" dans la sidebar
```

**Où obtenir l'accès ?**
- ServiceNow → Demande accès Azure OpenAI
- Équipe DevOps SCALe
- Mentionner : "Génération scripts UAT MES/GMBR"

---

### ✅ Option 2 : Ollama (100% GRATUIT, local)

**Installation en 3 minutes**

```bash
# 1. Installer Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 2. Télécharger le modèle (4.7 GB)
ollama pull llama3.1:8b

# 3. Lancer l'application
streamlit run app.py
# → Sélectionner "Ollama (Local) - GRATUIT"
```

**Avantages** :
- ✅ 100% gratuit, aucun coût
- ✅ Illimité (pas de quota)
- ✅ Privé : données restent en local
- ✅ Qualité très acceptable (⭐⭐⭐⭐/5)

**Requis** :
- 8 GB RAM minimum (16 GB recommandé)
- ~5 GB espace disque

👉 **Guide complet** : `FREE_LLM_GUIDE.md`

---

### ⚠️ Option 3 : Hugging Face (gratuit avec limites)

Pour tests uniquement (limites de requêtes)

```bash
export HUGGINGFACE_API_KEY="hf_..."
streamlit run app.py
```

---

### ❌ Option 4 : Claude API (PAYANT - Non recommandé)

Coût : ~$10-15 pour 684 activités

Uniquement si budget dédié disponible.

---

## 📚 Documentation fournie

| Document | Description |
|----------|-------------|
| **README.md** | Documentation utilisateur complète |
| **QUICKSTART.md** | Démarrage rapide en 5 minutes |
| **FREE_LLM_GUIDE.md** | 🆓 Guide des solutions GRATUITES (LIRE EN PRIORITÉ) |
| **OLLAMA_OPENSHIFT_GUIDE.md** | 🚀 Connexion à ton pod Ollama sur SCALe (SI TU AS DÉJÀ OLLAMA) |
| **DEPLOYMENT.md** | Déploiement OpenShift SCALe |
| **DOCKER_GUIDE.md** | Build et test Docker |
| **PROMPT_CUSTOMIZATION.md** | Personnalisation des prompts |
| **PROJECT_SUMMARY.md** | Vue technique du projet |

---

## 🚀 Démarrage ultra-rapide

### Avec Azure OpenAI Sanofi (si accès)

```bash
# 1. Extraire l'archive
tar -xzf uat_script_generator.tar.gz
cd uat_script_generator

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Configurer Azure
export AZURE_OPENAI_API_KEY="votre-clé"
export AZURE_OPENAI_ENDPOINT="https://..."

# 4. Lancer
streamlit run app.py

# 5. Sélectionner "Azure OpenAI (Sanofi)" dans la sidebar
# 6. Charger vos fichiers et générer !
```

### Avec Ollama (100% gratuit)

```bash
# 1. Installer Ollama
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.1:8b

# 2. Extraire et installer
tar -xzf uat_script_generator.tar.gz
cd uat_script_generator
pip install -r requirements.txt

# 3. Lancer
streamlit run app.py

# 4. Sélectionner "Ollama (Local) - GRATUIT"
# 5. Générer vos tests !
```

---

## 📊 Tests effectués

✅ **Parser de spécification** : Testé avec LTR-QU-OPE-2568366
- 33 sections extraites
- 19 étapes identifiées

✅ **Parser de scénario** : Testé avec LTR-QU-OPE-2762283
- 684 activités extraites

✅ **Pipeline complet** : Validé end-to-end

---

## 🎯 Prochaines étapes recommandées

1. **Choisir votre backend LLM** (recommandation : Azure OpenAI Sanofi si accès, sinon Ollama)
2. **Tester avec 5-10 activités** pour valider le résultat
3. **Générer un scénario complet** une fois satisfait
4. **Déployer sur OpenShift** si besoin d'un accès partagé

---

## 💡 Conseils d'utilisation

### Pour la meilleure qualité
1. Azure OpenAI Sanofi (GPT-4)
2. Claude API (si budget)

### Pour usage gratuit illimité
1. Ollama avec `llama3.1:8b` (local)

### Pour tests rapides
1. Hugging Face (limites applicables)

### Pour conformité GxP stricte
1. Azure OpenAI Sanofi (données dans tenant)
2. Ollama (100% local)
3. NE PAS utiliser Hugging Face ou Claude API (données externes)

---

## ❓ Questions fréquentes

### L'application peut-elle fonctionner sans connexion internet ?

**Oui** avec Ollama ! Tout fonctionne 100% en local.

### Combien coûte l'utilisation ?

- **Azure OpenAI Sanofi** : Gratuit pour vous (infrastructure Sanofi)
- **Ollama** : 0€
- **Hugging Face** : 0€ (avec limites)
- **Claude API** : ~$0.01 par activité

### Quelle est la vitesse de génération ?

Pour 10 activités :
- Azure OpenAI : ~30 secondes
- Ollama (GPU) : ~45 secondes
- Ollama (CPU) : ~2-3 minutes
- Hugging Face : Variable (30 sec à 5 min)

### Les données sont-elles sécurisées ?

- **Azure OpenAI Sanofi** : ✅ Données dans tenant Sanofi
- **Ollama** : ✅ 100% local, aucune donnée externe
- **Hugging Face** : ⚠️ Données envoyées sur serveurs externes
- **Claude API** : ⚠️ Données envoyées sur serveurs Anthropic

### Puis-je personnaliser le prompt ?

**Oui !** Voir `PROMPT_CUSTOMIZATION.md` pour 10 exemples de personnalisation.

---

## 📞 Support

### Documentation
Tous les guides sont dans l'archive `uat_script_generator.tar.gz`

### Problèmes techniques
- Problème Ollama → https://ollama.com/docs
- Problème Azure → Équipe DevOps SCALe
- Problème application → Vérifier les logs Streamlit

---

## ✨ Résumé

Vous avez maintenant **2 solutions GRATUITES** pour générer vos scripts de test UAT :

1. **Azure OpenAI Sanofi** (si accès disponible) → Meilleure qualité
2. **Ollama local** (toujours disponible) → 100% gratuit et privé

**Aucun coût récurrent**, **aucune limite de quota**, **conformité GxP**.

🎉 **Prêt à générer vos tests !**

---

**Fichiers livrés** :
- ✅ `uat_script_generator.tar.gz` (application complète)
- ✅ `FREE_LLM_GUIDE.md` (guide solutions gratuites)
- ✅ `PROJECT_SUMMARY.md` (vue technique)
- ✅ `QUICKSTART.md` (démarrage rapide)
- ✅ `DOCKER_GUIDE.md` (containerisation)
- ✅ `PROMPT_CUSTOMIZATION.md` (personnalisation)

**Date de livraison** : 9 février 2026  
**Version** : 2.0.0 (avec support LLM gratuits)
