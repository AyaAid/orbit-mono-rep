# Accueil et navigation

## Vue d'ensemble

La barre de navigation est présente sur toutes les pages. L'accueil présente la section « Projets » ; la liste des projets n'est pas encore développée.

**Fichiers** : `frontend/index.html`, `frontend/src/main.tsx`, `frontend/src/App.tsx`, `frontend/src/App.css`, `frontend/src/pages/HomePage.tsx`, `frontend/src/components/TopBar.tsx`

**Déroulement** : `frontend/index.html` charge `frontend/src/main.tsx`, qui affiche `App` dans un `BrowserRouter`. Aucun appel à l'API n'est fait sur l'accueil.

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

### `TopBar()`
**Fichier** : `frontend/src/components/TopBar.tsx`
**Rôle** : navigation globale.
**Entrée** : aucune.
**Sortie** : le logo, les liens « Projets » et « Documentation » (dossier `docs/` du dépôt sur GitHub) et le bouton « Nouveau projet ».
**Erreurs** : aucune.
**Utilisée par** : `App`.
**Appelle** : rien.

### `HomePage()`
**Fichier** : `frontend/src/pages/HomePage.tsx`
**Rôle** : page d'accueil.
**Entrée** : aucune.
**Sortie** : le titre « Projets » et sa description.
**Erreurs** : aucune.
**Utilisée par** : `App`, route `/`.
**Appelle** : rien.
