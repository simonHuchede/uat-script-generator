# 🚀 DÉMARRAGE RAPIDE - Tu as déjà Ollama sur SCALe !

## Situation : Pod Ollama existant sur OpenShift

Perfect ! Voici comment connecter l'application UAT Script Generator à ton pod Ollama **en 10 minutes**.

---

## ⚡ Configuration ultra-rapide

### Étape 1 : Identifier ton service Ollama (1 min)

```bash
# Se connecter à ton namespace
oc project ton-namespace

# Trouver le service Ollama
oc get svc | grep ollama

# Exemple de résultat :
# ollama-service   ClusterIP   10.96.123.45   <none>   11434/TCP
```

→ Note l'URL : **`http://ollama-service:11434`**

---

### Étape 2 : Configurer le déploiement (2 min)

```bash
# Éditer le fichier deployment-ollama.yaml
# Ligne 24, modifier :

env:
- name: OLLAMA_BASE_URL
  value: "http://ollama-service:11434"  # ← Ton service Ollama
```

---

### Étape 3 : Builder et déployer (5 min)

```bash
# 1. Extraire l'archive
tar -xzf uat_script_generator.tar.gz
cd uat_script_generator

# 2. Builder l'image
oc new-build --name=uat-script-generator --strategy=docker --binary=true
oc start-build uat-script-generator --from-dir=. --follow

# 3. Déployer avec la config Ollama
oc apply -f deployment-ollama.yaml

# 4. Attendre que le pod démarre
oc get pods -w
# Attendre "Running" + "1/1 Ready"
```

---

### Étape 4 : Accéder à l'application (1 min)

```bash
# Obtenir l'URL
oc get route uat-script-generator -o jsonpath='{.spec.host}'

# Exemple : uat-script-generator-ton-namespace.apps.scale.sanofi.com
```

Ouvre cette URL dans ton navigateur ! 🎉

---

### Étape 5 : Générer tes tests (1 min)

Dans l'interface web :

1. **Sidebar** → Sélectionner **"Ollama (Local) - GRATUIT"**
2. **URL Ollama** → Vérifier que c'est bien `http://ollama-service:11434`
3. **Charger tes fichiers** :
   - Spécification GMBR (.docx)
   - Scénario UATC (.xlsx)
   - Template Excel (.xlsx) - optionnel
4. **Cliquer** sur **"Générer les scripts de test"**
5. **Télécharger** le fichier Excel généré

---

## 🎯 Architecture de ta solution

```
┌──────────────────────────────────────────────────┐
│         Ton namespace OpenShift SCALe            │
│                                                  │
│  ┌─────────────────┐      ┌──────────────────┐  │
│  │                 │ http │                  │  │
│  │ UAT Generator   │─────▶│  Ollama Pod      │  │
│  │ (Streamlit)     │      │  (llama3.1:8b)   │  │
│  │ Port: 8501      │      │  Port: 11434     │  │
│  │                 │      │                  │  │
│  └─────────────────┘      └──────────────────┘  │
│         ▲                                        │
│         │                                        │
│  ┌──────┴────────┐                               │
│  │  Route HTTPS  │                               │
│  └───────────────┘                               │
│         ▲                                        │
└─────────┼────────────────────────────────────────┘
          │
   ┌──────┴──────┐
   │ Utilisateurs│
   │  (Browser)  │
   └─────────────┘
```

---

## ✅ Avantages de cette configuration

| Avantage | Détail |
|----------|--------|
| 💰 **0€** | Utilise ton Ollama existant, aucun coût |
| ⚡ **Rapide** | Communication interne (même namespace) |
| 🔒 **Privé** | Données restent dans ton namespace |
| ♾️ **Illimité** | Pas de quota, pas de limite |
| 🎯 **Simple** | Zéro configuration LLM supplémentaire |

---

## 🧪 Test de connectivité (optionnel)

Pour vérifier que tout fonctionne :

```bash
# 1. Se connecter au pod UAT Generator
oc get pods | grep uat-script-generator
oc rsh uat-script-generator-xxx

# 2. Tester la connexion à Ollama
curl http://ollama-service:11434/api/version

# Résultat attendu :
# {"version":"0.x.x"}

# 3. Quitter le pod
exit
```

---

## 🔧 Troubleshooting rapide

### Problème : "Connection refused"

```bash
# Vérifier que les deux pods sont dans le même namespace
oc get pods

# Vérifier que le service Ollama existe
oc get svc ollama-service

# Vérifier l'URL dans le deployment
oc get deployment uat-script-generator -o yaml | grep OLLAMA_BASE_URL
```

### Problème : "Model not found"

```bash
# Se connecter au pod Ollama
oc rsh ollama-pod-name

# Vérifier les modèles disponibles
ollama list

# Si llama3.1:8b manque, le télécharger
ollama pull llama3.1:8b
```

---

## 📊 Performance attendue

Avec ton Ollama sur SCALe :

| Nombre d'activités | Temps de génération |
|-------------------|---------------------|
| 10 activités | ~1-2 minutes |
| 50 activités | ~5-10 minutes |
| 100 activités | ~10-20 minutes |
| 684 activités (ton scénario complet) | ~1-2 heures |

---

## 📚 Documentation complète

Pour aller plus loin :
- **OLLAMA_OPENSHIFT_GUIDE.md** - Guide détaillé Ollama + OpenShift
- **DEPLOYMENT.md** - Guide complet de déploiement
- **README.md** - Documentation utilisateur complète

---

## 🎉 C'est prêt !

Tu peux maintenant générer tes scripts de test UAT **gratuitement et sans limite** en utilisant ton pod Ollama existant ! 🚀

**Rappel** : L'URL de ton app sera du type :
```
https://uat-script-generator-ton-namespace.apps.scale.sanofi.com
```

Bon tests ! 💪
