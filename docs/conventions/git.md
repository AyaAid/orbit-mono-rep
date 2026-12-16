# Conventions Git

Ces règles s'appliquent à tout le dépôt, frontend et backend.

## Branches principales

| Branche | Rôle |
|---|---|
| `main` | version stable, pour les démonstrations |
| `dev` | branche d'intégration, où arrivent toutes les PR de stories |

On ne pousse jamais directement sur `main` ni sur `dev` : tout passe par une PR. `dev` rejoint `main` par une PR, à la fin d'un sprint ou avant une démonstration.

## Une story, une branche, une PR

1. Crée ta branche à partir de `dev` à jour.
2. Travaille, committe, pousse.
3. Ouvre une PR vers `dev`.
4. Une fois relue et approuvée, la PR est fusionnée en **conservant ses commits** (« Create a merge commit »).

## Nom des branches

```
type/KAN-numéro-description-courte
```

| Type | Usage |
|---|---|
| `feature` | nouvelle fonctionnalité |
| `fix` | correction de bug |
| `docs` | documentation seule |
| `refactor` | changement de code sans effet visible |
| `chore` | outillage, configuration, maintenance |

La description est courte, en anglais, en minuscules, avec des tirets.

Exemples : `feature/KAN-51-create-project-form`, `fix/KAN-24-hide-secrets`.

## Messages de commit

```
KAN-numéro (zone) : verbe à l'infinitif et description
```

| Zone | Contenu concerné |
|---|---|
| `frontend` | dossier `frontend/` |
| `backend` | dossier `backend/` |
| `docs` | dossier `docs/` |
| `infra` | Kubernetes, Docker, CI |
| `repo` | fichiers de la racine |

Règles :

- message en anglais, commençant par un verbe (`add`, `fix`, `update`, `remove`, `rename`) ;
- une ligne, sans point final, 72 caractères maximum ;
- un commit = un changement cohérent.

Exemples :

```
KAN-51 (frontend) : add project creation form
KAN-22 (backend) : return 422 for invalid request bodies
KAN-67 (docs) : update contract with statuses and errors
```

Sans ticket Jira (outillage, maintenance) : remplace `KAN-numéro` par le type de la branche.

```
chore (repo) : add pull request template
```

## Titres de PR

Le titre reprend le format d'un commit, pour la story entière :

```
KAN-51 (frontend) : add project creation form
```

Une PR qui touche le frontend et le backend utilise la zone `repo`. La description suit le modèle de `.github/pull_request_template.md` : ce que fait la PR, comment la tester, ticket lié.

## Relecture

- Au moins une personne relit chaque PR avant fusion.
- Les commentaires de relecture sont traités dans la même branche, par de nouveaux commits.
- Avant de demander une relecture, on vérifie que le lint, le build et la documentation passent.

## Contrôles automatiques

Chaque PR vers `dev` ou `main` lance le workflow `.github/workflows/ci.yml`. Une PR ne peut être fusionnée que si tous les contrôles obligatoires sont verts et que la branche est à jour avec sa cible.

| Contrôle | Ce qu'il vérifie | Obligatoire |
|---|---|---|
| `frontend` | formatage Prettier, lint, types et build du dossier `frontend/` | oui |
| `docs` | build du site de documentation, donc liens cassés et erreurs de syntaxe | oui |
| `backend` | installation des dépendances verrouillées, formatage et lint ruff, build (compilation et import de l'application) et tests du dossier `backend/` | oui |

### Les lancer en local avant de pousser

Depuis `frontend/` :

```bash
npm run format:check
npm run lint
npm run typecheck
npm run build
```

Depuis `backend/` :

```bash
uv sync --locked
uv run ruff format --check .
uv run ruff check .
uv run python -m compileall -q src
PYTHONPATH=src uv run python -c "import api.main"
PYTHONPATH=src uv run python -m unittest discover -s tests
```

Depuis la racine du dépôt :

```bash
npm run docs:build
```

Depuis la racine du dépôt, deux commandes couvrent les deux côtés (Prettier pour le frontend, ruff pour le backend) :

```bash
make check
make format
```

`make check` vérifie le formatage sans rien modifier, `make format` corrige les fichiers automatiquement. Si `format:check` ou `ruff format --check` échoue, `make format` suffit.

### Quand un contrôle échoue

1. Ouvre l'onglet *Checks* de la PR et déplie l'étape en rouge pour lire l'erreur.
2. Corrige en local, committe, pousse : les contrôles se relancent seuls.
3. Si la PR est signalée « out-of-date », clique sur *Update branch*.

### Modifier un contrôle

Les noms `frontend`, `backend` et `docs` sont ceux inscrits dans la protection des branches. Renommer un job dans `ci.yml` demande de mettre à jour la règle (*Settings → Branches*) en même temps, sinon les PR restent bloquées en attente d'un contrôle qui n'existe plus. Un nouveau contrôle devient obligatoire en l'ajoutant à cette même règle, après sa première exécution.
