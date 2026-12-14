# Démarrage

## Récupérer le dépôt

```bash
git clone https://github.com/AyaAid/orbit-mono-rep.git
cd orbit-mono-rep
git switch dev
```

Le travail se fait à partir de la branche `dev` : voir les [conventions Git](./conventions/git.md).

## Lancer chaque partie

| Partie | Prérequis | Guide |
|---|---|---|
| Frontend | Node.js 20.19+ (20.x) ou 22.12+, npm | [Démarrage du frontend](./frontend/getting-started.md) |
| Backend | Python 3.12+, uv, PostgreSQL (via Docker Compose) ; Git, Docker, Minikube et `kubectl` pour déployer | `backend/README.md` |
| Documentation | Node.js, comme ci-dessus | voir ci-dessous |

Le frontend fonctionne sans backend grâce à son [mode mock](./frontend/getting-started.md#mode-mock).

Le backend a besoin de PostgreSQL. Depuis la racine du dépôt, démarre la base puis indique à l'API comment s'y connecter :

```bash
docker compose -f infra/docker-compose.yml up -d
export DATABASE_URL=postgresql://orbit:orbit-dev-password@localhost:5432/orbit
```

Sans `DATABASE_URL`, ou si la base ne répond pas, l'API refuse de démarrer avec un message explicite.

## Lancer la documentation

Depuis la racine du dépôt :

```bash
npm install
npm run docs:dev
```

Ouvre l'adresse affichée dans le terminal. Si le frontend tourne déjà sur le port 5173, VitePress en choisit un autre.

| Commande | Effet |
|---|---|
| `npm run docs:dev` | aperçu avec rechargement automatique |
| `npm run docs:build` | construit le site et signale les liens cassés |
| `npm run docs:preview` | sert le site construit |

N'expose pas ce serveur sur le réseau (`--host`) : sa version d'`esbuild` a une faille connue en développement.
