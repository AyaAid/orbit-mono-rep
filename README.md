# Orbit

Orbit déploie un dépôt Git contenant un `Dockerfile` : elle construit l'image, la déploie sur Kubernetes et renvoie l'URL de l'application.

## Organisation

| Dossier | Contenu |
|---|---|
| `frontend/` | interface React et TypeScript |
| `backend/` | API FastAPI qui déploie sur Minikube |
| `docs/` | documentation commune, rendue avec VitePress |

## Pour commencer

```bash
git clone https://github.com/AyaAid/orbit-mono-rep.git
cd orbit-mono-rep
git switch dev
```

- Frontend : `cd frontend`, puis `npm ci` et `npm run dev`. Il fonctionne sans backend avec `VITE_USE_MOCK=true`.
- Backend : voir `backend/README.md`.
- Documentation : `npm install` puis `npm run docs:dev` à la racine.

## Documentation

Tout est dans `docs/` : démarrage, contrat de l'API, conventions Git, pages du frontend et du backend.

## Contribuer

Le travail part de la branche `dev` et passe par une PR par story. Les règles sont dans `docs/conventions/git.md`.
