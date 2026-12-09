# Démarrage

## Prérequis

- Node.js 20.19 ou une version 20.x plus récente, ou Node.js 22.12 et plus (les versions 21.x et 22.0 à 22.11 ne conviennent pas)
- npm
- Le backend Orbit, pour que les appels à l'API aboutissent (inutile en mode mock)

## Installer et lancer

```bash
cd frontend
npm ci
npm run dev
```

L'application est servie sur `http://localhost:5173`.

## Commandes

À lancer depuis le dossier `frontend/`. La documentation se lance depuis la racine : voir le [démarrage général](../getting-started.md).

| Commande | Effet |
|---|---|
| `npm run dev` | serveur de développement |
| `npm run build` | vérification des types et build de production |
| `npm run preview` | sert le build de production |
| `npm run typecheck` | vérification des types |
| `npm run lint` | analyse ESLint |
| `npm run format` | formatage Prettier de `src/` |
| `npm run format:check` | vérifie le formatage Prettier sans modifier les fichiers |

## Variables d'environnement

| Variable | Valeur par défaut | Rôle |
|---|---|---|
| `VITE_API_TARGET` | `http://localhost:8000` | adresse du backend visée par le proxy de développement |
| `VITE_USE_MOCK` | `false` | `true` remplace l'API par une simulation dans le navigateur |

Pour la modifier sur ta machine, copie `frontend/.env.example` en `frontend/.env.local`.

En développement, les requêtes vers `/api/*` sont relayées au backend sans le préfixe `/api`. Le navigateur ne voit qu'une seule origine, ce qui évite les problèmes de CORS.

## Mode mock

Le mode mock permet de travailler sans backend. Ajoute cette ligne dans `frontend/.env.local`, puis relance `npm run dev` :

```
VITE_USE_MOCK=true
```

Seule la valeur `true` l'active. Le comportement simulé est décrit dans la page [Client API](./features/api-client.md#mode-mock).
