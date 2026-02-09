# Guide de déploiement OpenShift SCALe

Ce guide explique comment déployer l'application UAT Script Generator sur OpenShift SCALe (Sanofi).

## Prérequis

- Accès à OpenShift SCALe
- CLI `oc` configuré et connecté
- Projet/namespace dédié (ex: `resourceallocation-scale-25544613`)
- Clé API Anthropic stockée en secret

## Étape 1 : Préparation du code

```bash
# Cloner ou copier le code dans le repo snow-incidents-ai
cd snow-incidents-ai
git checkout -b feature/uat-script-generator

# Copier l'application
cp -r /chemin/vers/uat_script_generator apps/

# Commit et push
git add apps/uat_script_generator
git commit -m "Add UAT Script Generator application"
git push origin feature/uat-script-generator
```

## Étape 2 : Configuration du secret pour la clé API

### Option A : Utiliser Ollama (GRATUIT - RECOMMANDÉ)

Si tu as déjà un pod Ollama sur SCALe :

```bash
# Pas de secret nécessaire !
# Juste configurer l'URL du service Ollama

# Voir OLLAMA_OPENSHIFT_GUIDE.md pour la configuration complète
```

### Option B : Utiliser Azure OpenAI Sanofi

```bash
# Se connecter au namespace
oc project resourceallocation-scale-25544613

# Créer le secret avec les credentials Azure
oc create secret generic azure-openai-credentials \
  --from-literal=AZURE_OPENAI_API_KEY='your-azure-key' \
  --from-literal=AZURE_OPENAI_ENDPOINT='https://your-resource.openai.azure.com/'
```

### Option C : Utiliser Claude API (payant)

```bash
# Se connecter au namespace
oc project resourceallocation-scale-25544613

# Créer le secret avec la clé API Anthropic
oc create secret generic anthropic-api-key \
  --from-literal=ANTHROPIC_API_KEY='your-api-key-here'
```

## Étape 3 : Build de l'image Docker

### Option A : Build local et push vers le registry

```bash
# Se positionner dans le dossier de l'app
cd apps/uat_script_generator

# Build de l'image
docker build -t uat-script-generator:latest .

# Tag pour le registry OpenShift
docker tag uat-script-generator:latest \
  image-registry.openshift-image-registry.svc:5000/resourceallocation-scale-25544613/uat-script-generator:latest

# Login au registry OpenShift
oc whoami -t | docker login -u $(oc whoami) --password-stdin \
  image-registry.openshift-image-registry.svc:5000

# Push l'image
docker push image-registry.openshift-image-registry.svc:5000/resourceallocation-scale-25544613/uat-script-generator:latest
```

### Option B : BuildConfig OpenShift (recommandé)

```bash
# Créer un BuildConfig depuis le Dockerfile
oc new-build --name=uat-script-generator \
  --strategy=docker \
  --binary=true

# Lancer le build depuis le dossier local
oc start-build uat-script-generator --from-dir=. --follow
```

## Étape 4 : Déploiement de l'application

Créer un fichier `deployment.yaml` :

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: uat-script-generator
  namespace: resourceallocation-scale-25544613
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
        image: image-registry.openshift-image-registry.svc:5000/resourceallocation-scale-25544613/uat-script-generator:latest
        ports:
        - containerPort: 8501
          protocol: TCP
        env:
        # Option 1 : Ollama (GRATUIT - si pod Ollama existe)
        - name: OLLAMA_BASE_URL
          value: "http://ollama-service:11434"  # Adapter selon ton service Ollama
        
        # Option 2 : Azure OpenAI (décommenter si utilisé)
        # - name: AZURE_OPENAI_API_KEY
        #   valueFrom:
        #     secretKeyRef:
        #       name: azure-openai-credentials
        #       key: AZURE_OPENAI_API_KEY
        # - name: AZURE_OPENAI_ENDPOINT
        #   valueFrom:
        #     secretKeyRef:
        #       name: azure-openai-credentials
        #       key: AZURE_OPENAI_ENDPOINT
        
        # Option 3 : Claude API (décommenter si utilisé)
        # - name: ANTHROPIC_API_KEY
        #   valueFrom:
        #     secretKeyRef:
        #       name: anthropic-api-key
        #       key: ANTHROPIC_API_KEY
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 10
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: uat-script-generator
  namespace: resourceallocation-scale-25544613
spec:
  selector:
    app: uat-script-generator
  ports:
  - protocol: TCP
    port: 8501
    targetPort: 8501
  type: ClusterIP
---
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: uat-script-generator
  namespace: resourceallocation-scale-25544613
spec:
  to:
    kind: Service
    name: uat-script-generator
  port:
    targetPort: 8501
  tls:
    termination: edge
    insecureEdgeTerminationPolicy: Redirect
```

Appliquer le déploiement :

```bash
oc apply -f deployment.yaml
```

## Étape 5 : Vérification

```bash
# Vérifier le déploiement
oc get deployment uat-script-generator

# Vérifier les pods
oc get pods -l app=uat-script-generator

# Voir les logs
oc logs -f deployment/uat-script-generator

# Obtenir l'URL de l'application
oc get route uat-script-generator -o jsonpath='{.spec.host}'
```

L'application sera accessible à l'URL retournée par la dernière commande.

## Étape 6 : Mise à jour de l'application

```bash
# Rebuild l'image après modification du code
oc start-build uat-script-generator --from-dir=. --follow

# Forcer le redéploiement
oc rollout restart deployment/uat-script-generator

# Suivre le rollout
oc rollout status deployment/uat-script-generator
```

## Configuration du proxy Sanofi

Si l'application nécessite d'accéder à l'API Anthropic via le proxy Sanofi, ajouter les variables d'environnement :

```yaml
env:
- name: HTTP_PROXY
  value: "http://proxy.sanofi.com:8080"
- name: HTTPS_PROXY
  value: "http://proxy.sanofi.com:8080"
- name: NO_PROXY
  value: "localhost,127.0.0.1,.sanofi.com,.svc.cluster.local"
```

## Dépannage

### Problème : Pod en CrashLoopBackOff

```bash
# Voir les logs du pod
oc logs <pod-name>

# Vérifier les events
oc describe pod <pod-name>

# Vérifier que le secret existe
oc get secret anthropic-api-key
```

### Problème : Erreur de connexion à l'API

```bash
# Vérifier que la clé API est bien montée
oc rsh <pod-name>
echo $ANTHROPIC_API_KEY

# Tester la connectivité
curl -v https://api.anthropic.com
```

### Problème : Erreur SSL/TLS

Ajouter les certificats Sanofi :

```dockerfile
# Dans le Dockerfile
COPY sanofi-ca-bundle.crt /etc/pki/ca-trust/source/anchors/
RUN update-ca-trust
```

## Monitoring

```bash
# Voir les métriques
oc adm top pod -l app=uat-script-generator

# Voir les events
oc get events --sort-by='.lastTimestamp' | grep uat-script-generator
```

## Sécurité

- La clé API est stockée dans un Secret Kubernetes
- L'application ne persiste aucune donnée sensible
- Tous les fichiers uploadés sont temporaires et supprimés après traitement
- Route avec TLS activé (HTTPS)

## Scalabilité

Pour augmenter le nombre de réplicas :

```bash
oc scale deployment/uat-script-generator --replicas=3
```

Note : Streamlit n'est pas conçu pour être hautement scalable. Pour une charge importante, considérer une architecture différente.

## Backup et restore

Les données de l'application sont éphémères (pas de persistence). Seul le code doit être versionné dans Git.

## Support

Pour toute question, contacter l'équipe MES Validation ou l'équipe DevOps SCALe.
