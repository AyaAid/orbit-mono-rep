# Page d'un projet

## Vue d'ensemble

L'utilisateur suit le déploiement d'un projet : son statut, les étapes franchies, l'erreur éventuelle et, quand tout est prêt, l'adresse publique de l'application. La page s'actualise toutes les 3 secondes jusqu'au statut `READY` ou `FAILED`. La mise en page suit les écrans « 06 · déploiement en cours », « 07 · READY », « 08 · FAILED » et « 09 · Projet introuvable » des maquettes Figma.

**Adresse** : `/projects/:id`

**Fichiers** : `frontend/src/pages/ProjectPage.tsx`, `frontend/src/projects/useProject.ts`, `frontend/src/projects/deployment.ts`, `frontend/src/projects/DeploymentProgress.tsx`, `frontend/src/projects/StatusPanel.tsx`, `frontend/src/projects/ProjectDetails.tsx`, `frontend/src/projects/ProjectNotFound.tsx`, `frontend/src/projects/LoadError.tsx`, et les [composants partagés](./components.md)

**Déroulement** : ouverture de la page → `useProject` → `api.getInstance` (`GET /instances/{id}`) → affichage → nouvel appel 3 s plus tard tant que le déploiement n'est pas terminé.

## Ce qui s'affiche

| Situation | Affichage |
|---|---|
| Chargement | « Chargement du projet… » |
| `QUEUED` à `STARTING` | progression, encart « Déploiement en cours » |
| `READY` | progression complète, lien et bouton vers l'application |
| `FAILED` | étape en échec, message d'erreur, boutons « Créer un nouveau projet » et « Copier l'erreur » |
| 404, ou 422 (identifiant mal formé) | écran « Projet introuvable » |
| API injoignable ou erreur 5xx au premier chargement | bannière avec un bouton « Réessayer » |
| Autre erreur HTTP au premier chargement | même bannière, avec le code |
| Échec d'une actualisation | le dernier état reste affiché, un nouvel essai suit 3 s plus tard |

## Informations lues sur l'instance

- **Étape en échec** : elle vient de `failed_step`. Si l'API ne la renseigne pas (instance échouée avant la mise à jour du backend), le titre dit seulement que le déploiement a échoué et aucune étape n'est marquée en échec.
- **Namespace** : il vient de `namespace`, le namespace réellement créé sur le cluster ; il est renseigné dès le début du déploiement (`DEPLOYING`), y compris si l'instance échoue ensuite ; la ligne affiche un tiret avant.
- **Date de création** : elle vient de `created_at`, affichée au format français (« 17 décembre 2026 à 09:30 »).

Avec le vrai backend, un identifiant inconnu ou mal formé mène au même écran « Projet introuvable ».

Pour essayer la page sans backend, utilise le [mode mock](./api-client.md#mode-mock). Les projets simulés sont gardés en mémoire : recharger la page affiche « Projet introuvable ».

## Fonctions

### `ProjectPage()`
**Fichier** : `frontend/src/pages/ProjectPage.tsx`
**Rôle** : page d'un projet ; repart de zéro quand l'identifiant change.
**Entrée** : `id`, lu dans l'URL.
**Sortie** : le chargement, le projet, l'écran 404 ou la bannière d'erreur.
**Erreurs** : celles de `useProject`, affichées à l'écran.
**Utilisée par** : `App`, route `/projects/:id`.
**Appelle** : `useProject`, `ProjectNotFound`, `LoadError`, `StatusBadge`, `DeploymentProgress`, `StatusPanel`, `ProjectDetails`.

### `useProject(id)`
**Fichier** : `frontend/src/projects/useProject.ts`
**Rôle** : charge un projet et l'actualise jusqu'à la fin du déploiement.
**Entrée** : `id` (`string`).
**Sortie** : `state` (`ProjectState`) et `retry()`.
**Erreurs** : rien n'est levé. Un 404, ou un 422 (le backend refuse un identifiant qui n'a pas la forme attendue), donne `notFound` ; un autre échec au premier chargement donne `failedToLoad` avec le code HTTP, ou `null` si le réseau échoue.
**Utilisée par** : `ProjectPage`.
**Appelle** : `api.getInstance`, `isFinished`.

### `isFinished(status)`
**Fichier** : `frontend/src/projects/deployment.ts`
**Rôle** : dit si un statut ne changera plus.
**Entrée** : `status` (`InstanceStatus`).
**Sortie** : `true` pour `READY` et `FAILED`.
**Erreurs** : aucune.
**Utilisée par** : `useProject`, `DeploymentProgress`.
**Appelle** : rien.

### `failedStep(project)`
**Fichier** : `frontend/src/projects/deployment.ts`
**Rôle** : donne l'étape à laquelle un projet a échoué, telle que l'API la renvoie.
**Entrée** : `project` (`Instance`).
**Sortie** : la valeur de `failed_step` (`DeploymentStep`), ou `null` si l'API ne la renseigne pas.
**Erreurs** : aucune.
**Utilisée par** : `DeploymentProgress`, `StatusPanel`.
**Appelle** : rien.

### `DeploymentProgress(props)`
**Fichier** : `frontend/src/projects/DeploymentProgress.tsx`
**Rôle** : montre les cinq étapes et si la page s'actualise encore.
**Entrée** : `project` (`Instance`).
**Sortie** : la barre de progression.
**Erreurs** : aucune.
**Utilisée par** : `ProjectPage`.
**Appelle** : `failedStep`, `isFinished`, `Card`, `Step`.

### `StatusPanel(props)`
**Fichier** : `frontend/src/projects/StatusPanel.tsx`
**Rôle** : encart adapté au statut : attente, application en ligne ou échec.
**Entrée** : `project` (`Instance`).
**Sortie** : l'encart.
**Erreurs** : affiche `project.error` en cas d'échec.
**Utilisée par** : `ProjectPage`.
**Appelle** : `failedStep`, presse-papiers du navigateur.

### `ProjectDetails(props)`
**Fichier** : `frontend/src/projects/ProjectDetails.tsx`
**Rôle** : liste les informations techniques du projet.
**Entrée** : `project` (`Instance`).
**Sortie** : identifiant, namespace, image, URL publique et date de création (`created_at`).
**Erreurs** : aucune ; une valeur absente est remplacée par un texte ou un tiret.
**Utilisée par** : `ProjectPage`.
**Appelle** : rien.

### `ProjectNotFound()`
**Fichier** : `frontend/src/projects/ProjectNotFound.tsx`
**Rôle** : écran affiché quand aucun projet ne correspond à l'adresse.
**Entrée** : aucune.
**Sortie** : le message 404 et un lien vers l'accueil.
**Erreurs** : aucune.
**Utilisée par** : `ProjectPage`.
**Appelle** : rien.

### `LoadError(props)`
**Fichier** : `frontend/src/projects/LoadError.tsx`
**Rôle** : bannière affichée quand un projet, ou la liste des projets, ne peut pas être chargé.
**Entrée** : `httpStatus` (`number` ou `null`), `onRetry` et `subject` (`'project'` par défaut, ou `'projects'` pour l'accueil, ce qui met le message au pluriel).
**Sortie** : le message et le bouton « Réessayer ».
**Erreurs** : aucune.
**Utilisée par** : `ProjectPage`, `HomePage`.
**Appelle** : `AlertBanner`, `Button`, `onRetry`.

## Internal helpers

- `load()` (`useProject.ts`) : demande le projet une fois et programme l'actualisation suivante.
- `retry()` (`useProject.ts`) : relance le chargement après un échec.
- `stepState(index, reached, status)` (`DeploymentProgress.tsx`) : état visuel d'une étape.
- `PendingPanel()`, `ReadyPanel(props)`, `FailedPanel(props)` (`StatusPanel.tsx`) : les trois variantes de l'encart.
- `failureAdvice(error)` (`StatusPanel.tsx`) : conseil affiché sous l'erreur.
- `copyError()` (`StatusPanel.tsx`) : copie le message d'erreur.
- `DetailRow(props)` (`ProjectDetails.tsx`) : une ligne libellé et valeur.
- `formatCreatedAt(createdAt)` (`ProjectDetails.tsx`) : met `created_at` en forme pour l'affichage français.
- `ProjectOverview(props)`, `ProjectView(props)` (`ProjectPage.tsx`) : affichage d'un projet chargé, et choix de la vue.
