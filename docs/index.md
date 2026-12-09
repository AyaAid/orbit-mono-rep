# Orbit

Orbit est une petite plateforme de déploiement : à partir d'un dépôt Git contenant un `Dockerfile`, elle construit l'image, la déploie sur Kubernetes et renvoie l'URL de l'application.

Ce dépôt réunit le frontend et le backend, ainsi que leur documentation commune.

## Parcourir la documentation

- [Démarrage](./getting-started.md) : installer le dépôt et lancer chaque partie.
- [Contrat de l'API](./contract/index.md) : ce que le frontend et le backend se promettent.
- [Conventions Git](./conventions/git.md) : noms des branches, des commits et des PR.
- [Frontend](./frontend/index.md) : l'interface React, page par fonctionnalité.
- [Backend](./backend/index.md) : l'API FastAPI.

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `frontend/` | interface React et TypeScript |
| `backend/` | API FastAPI qui déploie sur Minikube |
| `docs/` | cette documentation, rendue avec VitePress |
