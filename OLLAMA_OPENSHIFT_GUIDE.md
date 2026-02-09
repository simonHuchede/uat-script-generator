# 🚀 Connexion à Ollama sur OpenShift SCALe

## Situation : Tu as déjà un pod Ollama qui tourne

Parfait ! Voici comment connecter l'application UAT Script Generator à ton pod Ollama existant.

---

## 🔍 Étape 1 : Obtenir l'URL de ton pod Ollama

### Option A : Via Service interne (recommandé)

```bash
# Se connecter au namespace
oc project ton-namespace

# Lister les services
oc get svc | grep ollama

# Exemple de résultat :
# ollama-service   ClusterIP   10.96.123.45   <none>   11434/TCP   5d
```

L'URL sera : `http://ollama-service:11434`

### Option B : Via Route (si exposé publiquement)

```bash
# Lister les routes
oc get route | grep ollama

# Exemple de résultat :
# ollama-route   ollama-yournamespace.apps.scale.sanofi.com
```

L'URL sera : `https://ollama-yournamespace.apps.scale.sanofi.com`

### Option C : Via nom du pod directement

```bash
# Lister les pods
oc get pods | grep ollama

# Exemple de résultat :
# ollama-deployment-7d9f8b5c4-xyz12   1/1   Running
```

L'URL sera : `http://ollama-deployment-7d9f8b5c4-xyz12:11434`

⚠️ **Note** : Le nom du pod change à chaque redémarrage, préférer le Service ou la Route.

---

## ⚙️ Étape 2 : Configurer l'application

### Méthode 1 : Variable d'environnement (recommandé)

```bash
# Définir l'URL Ollama
export OLLAMA_BASE_URL="http://ollama-service:11434"

# Lancer l'application
streamlit run app.py
```

### Méthode 2 : Via l'interface Streamlit

1. Lancer l'application : `streamlit run app.py`
2. Dans la sidebar, sélectionner **"Ollama (Local) - GRATUIT"**
3. Dans le champ **"URL Ollama"**, saisir : `http://ollama-service:11434`
4. Générer les tests normalement

---

## 🐳 Étape 3 : Déployer l'app UAT Generator sur le même namespace

Pour que les deux pods puissent communiquer facilement :

```bash
# 1. Se placer dans le namespace où Ollama tourne
oc project ton-namespace-avec-ollama

# 2. Builder l'image UAT Generator
oc new-build --name=uat-script-generator --strategy=docker --binary=true
oc start-build uat-script-generator --from-dir=. --follow

# 3. Créer le déploiement avec la variable OLLAMA_BASE_URL
cat <<EOF | oc apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: uat-script-generator
spec:
  replicas: 1
  selector:
    matchLabels:
      app: uat-script-generator
  template:
    metadata:
      labels:
        app: uat-script-generator
    spec:
      containers:
      - name: uat-script-generator
        image: image-registry.openshift-image-registry.svc:5000/ton-namespace/uat-script-generator:latest
        ports:
        - containerPort: 8501
        env:
        - name: OLLAMA_BASE_URL
          value: "http://ollama-service:11434"  # ← Ton service Ollama
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
---
apiVersion: v1
kind: Service
metadata:
  name: uat-script-generator
spec:
  selector:
    app: uat-script-generator
  ports:
  - protocol: TCP
    port: 8501
    targetPort: 8501
---
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: uat-script-generator
spec:
  to:
    kind: Service
    name: uat-script-generator
  port:
    targetPort: 8501
  tls:
    termination: edge
    insecureEdgeTerminationPolicy: Redirect
EOF
```

---

## ✅ Étape 4 : Vérifier la connexion

```bash
# Obtenir l'URL de l'application
oc get route uat-script-generator -o jsonpath='{.spec.host}'

# Exemple : uat-script-generator-ton-namespace.apps.scale.sanofi.com
```

Accéder à l'URL et vérifier que :
1. L'application charge correctement
2. Dans la sidebar, "Ollama" est sélectionnable
3. L'URL Ollama affiche ton service

---

## 🧪 Étape 5 : Tester la génération

1. Charger tes fichiers (spec .docx + scénario .xlsx)
2. Sélectionner **"Ollama (Local) - GRATUIT"**
3. Vérifier que l'URL Ollama est correcte
4. Cliquer sur **"Générer les scripts de test"**

Si tout fonctionne, tu verras :
- "🤖 Génération des tests via LLM..."
- Barre de progression
- Tests générés et affichés

---

## 🔧 Troubleshooting

### Erreur : "Connection refused" ou "Failed to connect to Ollama"

**Cause** : L'application ne peut pas joindre le pod Ollama

**Solutions** :

1. **Vérifier que les pods sont dans le même namespace**
   ```bash
   oc get pods -n ton-namespace
   # Les deux pods doivent apparaître
   ```

2. **Vérifier que le Service existe**
   ```bash
   oc get svc ollama-service
   # Doit afficher le service
   ```

3. **Tester la connectivité depuis le pod UAT Generator**
   ```bash
   # Obtenir le nom du pod
   oc get pods | grep uat-script-generator
   
   # Se connecter au pod
   oc rsh uat-script-generator-xxx
   
   # Tester la connexion
   curl http://ollama-service:11434/api/version
   # Doit retourner une version JSON
   ```

4. **Vérifier les NetworkPolicies**
   ```bash
   oc get networkpolicies
   # S'assurer qu'aucune policy ne bloque la communication
   ```

### Erreur : "Model not found"

**Cause** : Le modèle n'est pas chargé dans Ollama

**Solution** :

```bash
# Se connecter au pod Ollama
oc rsh ollama-pod-name

# Lister les modèles disponibles
ollama list

# Si llama3.1:8b n'apparaît pas, le télécharger
ollama pull llama3.1:8b
```

### Erreur : "Timeout" lors de la génération

**Cause** : Le pod Ollama manque de ressources ou le modèle est lent

**Solutions** :

1. **Augmenter les ressources du pod Ollama**
   ```bash
   oc edit deployment ollama-deployment
   # Augmenter memory: "4Gi" et cpu: "2000m"
   ```

2. **Augmenter le timeout dans l'app**
   Modifier `generators/llm_generator_free.py` ligne du timeout :
   ```python
   timeout=600  # 10 minutes au lieu de 5
   ```

---

## 📊 Configuration optimale

Pour de meilleures performances avec Ollama sur OpenShift :

### Ressources recommandées pour le pod Ollama

```yaml
resources:
  requests:
    memory: "4Gi"
    cpu: "2000m"
  limits:
    memory: "8Gi"
    cpu: "4000m"
```

### Ressources recommandées pour UAT Script Generator

```yaml
resources:
  requests:
    memory: "512Mi"
    cpu: "250m"
  limits:
    memory: "2Gi"
    cpu: "1000m"
```

---

## 🎯 Architecture finale

```
┌─────────────────────────────────────────────────┐
│         Namespace OpenShift SCALe               │
│                                                 │
│  ┌──────────────────┐     ┌─────────────────┐  │
│  │                  │     │                 │  │
│  │  UAT Generator   │────▶│  Ollama Pod     │  │
│  │  (Streamlit)     │     │  (llama3.1:8b)  │  │
│  │                  │     │                 │  │
│  └──────────────────┘     └─────────────────┘  │
│          ▲                                      │
│          │                                      │
│          │ HTTPS                                │
│          │                                      │
│  ┌──────────────────┐                           │
│  │   Route/Ingress  │                           │
│  └──────────────────┘                           │
│          ▲                                      │
└──────────┼──────────────────────────────────────┘
           │
           │
    ┌──────┴───────┐
    │   Utilisateur│
    │   (Browser)  │
    └──────────────┘
```

---

## ✅ Checklist de déploiement

- [ ] Pod Ollama opérationnel
- [ ] Modèle llama3.1:8b chargé dans Ollama
- [ ] Service Ollama créé et accessible
- [ ] Application UAT Generator buildée
- [ ] Variable OLLAMA_BASE_URL configurée
- [ ] Route exposée pour l'accès utilisateur
- [ ] Test de génération réussi avec fichiers réels

---

## 💡 Astuces

### Partager le pod Ollama avec plusieurs apps

Si tu as plusieurs applications qui utilisent Ollama :

```bash
# Créer un Service générique
apiVersion: v1
kind: Service
metadata:
  name: shared-ollama
spec:
  selector:
    app: ollama
  ports:
  - port: 11434
    targetPort: 11434
```

Toutes les apps peuvent alors utiliser `http://shared-ollama:11434`

### Logs et monitoring

```bash
# Voir les logs Ollama
oc logs -f deployment/ollama

# Voir les logs UAT Generator
oc logs -f deployment/uat-script-generator

# Surveiller les ressources
oc adm top pod ollama-xxx
oc adm top pod uat-script-generator-xxx
```

---

## 🎉 C'est prêt !

Ton application UAT Script Generator peut maintenant utiliser ton pod Ollama existant sur SCALe, **100% gratuit et illimité** ! 🚀

**Temps de génération estimé** (avec Ollama) :
- 10 activités : ~1-2 minutes
- 50 activités : ~5-10 minutes
- 684 activités : ~1-2 heures

Aucun coût, aucune limite de quota ! 💰✅
