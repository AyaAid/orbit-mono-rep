# Accueil et navigation

## Vue d'ensemble

La barre de navigation est présente sur toutes les pages. L'accueil présente la section « Projets » ; la liste des projets n'est pas encore développée.

**Fichiers** : `index.html`, `src/main.tsx`, `src/App.tsx`, `src/App.css`, `src/pages/HomePage.tsx`, `src/components/TopBar.tsx`

**Déroulement** : `index.html` charge `src/main.tsx`, qui affiche `App` dans un `BrowserRouter`. Aucun appel à l'API n'est fait sur l'accueil.

| Adresse | Page |
|---|---|
| `/` | accueil |
| `/projects/new` | [création de projet](./project-creation.md) |
| `/projects/:id` | page d'un projet |
| autre | redirection vers `/` |

## Fonctions

### `App()`
**Fichier** : `src/App.tsx`
**Rôle** : composant racine : la barre de navigation et la page correspondant à l'URL.
**Entrée** : aucune.
**Sortie** : `TopBar` et la page active.
**Erreurs** : une adresse inconnue redirige vers `/`.
**Utilisée par** : `src/main.tsx`.
**Appelle** : `TopBar`, `HomePage`, `NewProjectPage`, `ProjectPage`.

### `TopBar()`
**Fichier** : `src/components/TopBar.tsx`
**Rôle** : navigation globale.
**Entrée** : aucune.
**Sortie** : le logo, les liens « Projets » et « Documentation » (dossier `docs/` sur GitHub) et le bouton « Nouveau projet ».
**Erreurs** : aucune.
**Utilisée par** : `App`.
**Appelle** : rien.

### `HomePage()`
**Fichier** : `src/pages/HomePage.tsx`
**Rôle** : page d'accueil.
**Entrée** : aucune.
**Sortie** : le titre « Projets » et sa description.
**Erreurs** : aucune.
**Utilisée par** : `App`, route `/`.
**Appelle** : rien.
