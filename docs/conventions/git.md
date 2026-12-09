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
