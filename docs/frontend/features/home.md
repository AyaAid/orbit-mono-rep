# Accueil et navigation

## Vue d'ensemble

La barre de navigation est présente sur toutes les pages. L'accueil liste les projets que ce navigateur a créés : le contrat n'a pas d'endpoint de liste, donc la liste est mémorisée dans le `localStorage` (clé `orbit.projects`). Chaque ligne affiche le nom, le dépôt, le statut et l'ancienneté, et renvoie vers la [page du projet](./project-detail.md). Sans projet, un état vide propose de déployer un dépôt. Si l'API ne répond pas, une bannière avec « Réessayer » s'affiche au-dessus de la liste, qui reste visible avec les dernières valeurs connues.

**Fichiers** : `frontend/index.html`, `frontend/src/main.tsx`, `frontend/src/App.tsx`, `frontend/src/App.css`, `frontend/src/pages/HomePage.tsx`, `frontend/src/projects/useKnownProjects.ts`, `frontend/src/projects/knownProjects.ts`, `frontend/src/projects/elapsedTime.ts`, `frontend/src/projects/ProjectList.tsx`, `frontend/src/projects/EmptyState.tsx`, `frontend/src/projects/LoadError.tsx`, et les [composants partagés](./components.md), dont `TopBar` et `ProjectRow`

**Déroulement** : `frontend/index.html` charge `frontend/src/main.tsx`, qui affiche `App` dans un `BrowserRouter`. Sur l'accueil, `useKnownProjects` lit le stockage local, appelle `api.getInstance` (`GET /instances/{id}`) pour chaque projet connu, retire ceux que l'API ne connaît plus (404 ou 422), enregistre le résultat et recommence toutes les 3 s tant qu'un déploiement n'est pas terminé. Le projet est ajouté au stockage à la création, par `rememberProject` (voir [création de projet](./project-creation.md)).

| Adresse | Page |
|---|---|
| `/` | accueil |
| `/projects/new` | [création de projet](./project-creation.md) |
| `/projects/:id` | [page d'un projet](./project-detail.md) |
| autre | redirection vers `/` |

## Fonctions

### `App()`
**Fichier** : `frontend/src/App.tsx`
**Rôle** : composant racine : la barre de navigation et la page correspondant à l'URL.
**Entrée** : aucune.
**Sortie** : `TopBar` et la page active.
**Erreurs** : une adresse inconnue redirige vers `/`.
**Utilisée par** : `frontend/src/main.tsx`.
**Appelle** : `TopBar`, `HomePage`, `NewProjectPage`, `ProjectPage`.

### `HomePage()`
**Fichier** : `frontend/src/pages/HomePage.tsx`
**Rôle** : page d'accueil : le titre, la liste des projets connus ou l'état vide, et la bannière d'erreur si l'API ne répond pas.
**Entrée** : aucune.
**Sortie** : `LoadError` (si `failure`), le titre « Projets » avec le bouton « Nouveau projet » (seulement s'il y a des projets), puis `ProjectList` ou `EmptyState`.
**Erreurs** : un échec de chargement s'affiche dans la bannière, sans stacktrace, et la liste reste affichée.
**Utilisée par** : `App`, route `/`.
**Appelle** : `useKnownProjects`, `LoadError`, `ProjectList`, `EmptyState`, `PageHeader`, `Button`.

### `useKnownProjects()`
**Fichier** : `frontend/src/projects/useKnownProjects.ts`
**Rôle** : donne les projets mémorisés par ce navigateur et actualise leur statut tant qu'un déploiement n'est pas terminé.
**Entrée** : aucune.
**Sortie** : `projects` (`KnownProject[]`), `failure` (`LoadFailure` ou `null`), `now` (l'heure du dernier chargement, en ms) et `retry()`.
**Erreurs** : rien n'est levé. Un 404 ou un 422 retire le projet de la liste ; tout autre échec garde le projet avec ses dernières valeurs et renseigne `failure` (`httpStatus` vaut `null` si le réseau échoue). L'actualisation s'arrête tant que `failure` est renseigné : « Réessayer » la relance.
**Utilisée par** : `HomePage`.
**Appelle** : `api.getInstance`, `readKnownProjects`, `writeKnownProjects`, `toKnownProject`, `isFinished`.

### `ProjectList(props)`
**Fichier** : `frontend/src/projects/ProjectList.tsx`
**Rôle** : affiche le nombre de projets et une ligne par projet.
**Entrée** : `projects` (`KnownProject[]`) et `now` (`number`).
**Sortie** : le bloc de liste.
**Erreurs** : aucune.
**Utilisée par** : `HomePage`.
**Appelle** : `ProjectRow`, `formatElapsedTime`.

### `EmptyState()`
**Fichier** : `frontend/src/projects/EmptyState.tsx`
**Rôle** : état de l'accueil quand aucun projet n'est connu : illustration, explication et bouton « Déployer un dépôt ».
**Entrée** : aucune.
**Sortie** : l'encart d'état vide.
**Erreurs** : aucune.
**Utilisée par** : `HomePage`.
**Appelle** : `Button`.

### `readKnownProjects()`
**Fichier** : `frontend/src/projects/knownProjects.ts`
**Rôle** : lit les projets mémorisés par ce navigateur.
**Entrée** : aucune.
**Sortie** : un tableau de `KnownProject`.
**Erreurs** : stockage indisponible, JSON invalide ou entrées mal formées : le tableau est vide ou filtré, rien n'est levé.
**Utilisée par** : `useKnownProjects`, `rememberProject`.
**Appelle** : `localStorage`.

### `writeKnownProjects(projects)`
**Fichier** : `frontend/src/projects/knownProjects.ts`
**Rôle** : enregistre la liste des projets mémorisés.
**Entrée** : `projects` (`KnownProject[]`).
**Sortie** : rien.
**Erreurs** : stockage plein ou bloqué : l'écriture est ignorée, rien n'est levé.
**Utilisée par** : `useKnownProjects`, `rememberProject`.
**Appelle** : `localStorage`.

### `rememberProject(instance, now)`
**Fichier** : `frontend/src/projects/knownProjects.ts`
**Rôle** : ajoute un projet qui vient d'être créé en tête de la liste mémorisée, sans doublon.
**Entrée** : `instance` (`Instance`) et `now` (`number`, la date de création ; l'heure courante par défaut).
**Sortie** : rien.
**Erreurs** : voir `writeKnownProjects`.
**Utilisée par** : `useCreateProject`.
**Appelle** : `readKnownProjects`, `toKnownProject`, `writeKnownProjects`.

### `toKnownProject(instance, createdAt)`
**Fichier** : `frontend/src/projects/knownProjects.ts`
**Rôle** : garde d'une instance ce que l'accueil affiche (identifiant, nom, dépôt, statut) et la date de création, que l'API ne fournit pas.
**Entrée** : `instance` (`Instance`) et `createdAt` (`number`).
**Sortie** : un `KnownProject`.
**Erreurs** : aucune.
**Utilisée par** : `useKnownProjects`, `rememberProject`.
**Appelle** : rien.

### `formatElapsedTime(from, now)`
**Fichier** : `frontend/src/projects/elapsedTime.ts`
**Rôle** : écrit le temps écoulé depuis la création : « À l'instant », « Il y a 30 s », « Il y a 2 min », « Il y a 1 h » ou « Il y a 3 j ».
**Entrée** : `from` et `now` (`number`, en ms).
**Sortie** : un texte en français.
**Erreurs** : une date dans le futur est ramenée à « À l'instant ».
**Utilisée par** : `ProjectList`.
**Appelle** : rien.

## Internal helpers

- `refresh()` (`useKnownProjects.ts`) : interroge l'API pour chaque projet connu, met à jour le stockage et programme l'actualisation suivante.
- `retry()` (`useKnownProjects.ts`) : relance le chargement après un échec.
- `isKnownProject(value)` (`knownProjects.ts`) : vérifie qu'une entrée du stockage a la forme attendue.
