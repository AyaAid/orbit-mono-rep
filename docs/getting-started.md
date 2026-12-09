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
| Backend | Python 3.12+, uv ; Git, Docker, Minikube et `kubectl` pour déployer | `backend/README.md` |
| Documentation | Node.js, comme ci-dessus | voir ci-dessous |

Le frontend fonctionne sans backend grâce à son [mode mock](./frontend/getting-started.md#mode-mock).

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
