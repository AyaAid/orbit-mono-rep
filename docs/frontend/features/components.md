# Composants

## Vue d'ensemble

Les éléments d'interface réutilisables sont dans `frontend/src/components/ui/`. Ils portent les mêmes noms que sur la planche « Composants » des maquettes Figma.

Chaque composant a son style dans un fichier `.module.css` à côté de lui. `frontend/src/App.css` ne contient plus que les couleurs et les réglages de base.

## Correspondance avec Figma

| Composant | Dans Figma | Variantes Figma → props |
|---|---|---|
| `Button` | Button | Type=Primary, Secondary → `variant` |
| `StatusBadge` | StatusBadge | Status → `status` |
| `TextField` | TextField | State=Default, Error → `error` |
| `Step` | Step | State=Done, Current, Pending, Failed → `state` |
| `ProjectRow` | ProjectRow | aucune |
| `TopBar` | TopBar | aucune |

`Card`, `Callout`, `AlertBanner`, `PageHeader`, `Breadcrumb` et `Page` n'ont pas de composant sur la planche : ce sont des éléments répétés dans les écrans.

## Fonctions

### `Button(props)`
**Fichier** : `frontend/src/components/ui/Button.tsx`
**Rôle** : bouton d'action ; devient un lien interne, un lien externe ou un bouton selon ses props.
**Entrée** : `variant` (`primary` par défaut, ou `secondary`), puis `to`, ou `href`, ou les attributs d'un `button`.
**Sortie** : un `Link` si `to` est donné, un `a` si `href` est donné, sinon un `button` de type `button`.
**Erreurs** : aucune.
**Utilisée par** : `TopBar`, `ProjectForm`, `StatusPanel`, `LoadError`, `ProjectNotFound`.
**Appelle** : rien.

### `StatusBadge(props)`
**Fichier** : `frontend/src/components/ui/StatusBadge.tsx`
**Rôle** : affiche un statut sous forme d'étiquette colorée.
**Entrée** : `status` (`InstanceStatus`).
**Sortie** : l'étiquette.
**Erreurs** : aucune.
**Utilisée par** : `PipelinePanel`, `ProjectPage`, `ProjectRow`.
**Appelle** : rien.

### `TextField(props)`
**Fichier** : `frontend/src/components/ui/TextField.tsx`
**Rôle** : champ avec libellé et texte d'aide, remplacé par le message d'erreur.
**Entrée** : `id`, `label`, `helper`, `error` facultatif et les attributs d'un `input`.
**Sortie** : le champ, relié à son message pour les lecteurs d'écran.
**Erreurs** : aucune.
**Utilisée par** : `ProjectForm`.
**Appelle** : rien.

### `Step(props)`
**Fichier** : `frontend/src/components/ui/Step.tsx`
**Rôle** : une étape de la barre de progression.
**Entrée** : `state` (`done`, `current`, `pending` ou `failed`), `label`, `caption` et `isReached` facultatif.
**Sortie** : un élément de liste avec sa pastille et ses deux textes.
**Erreurs** : aucune.
**Utilisée par** : `DeploymentProgress`.
**Appelle** : rien.

### `ProjectRow(props)`
**Fichier** : `frontend/src/components/ui/ProjectRow.tsx`
**Rôle** : ligne de la liste des projets, prévue pour KAN-55.
**Entrée** : `to`, `name`, `repositoryUrl`, `status` (`InstanceStatus`) et `date` (texte déjà mis en forme).
**Sortie** : une ligne cliquable ; la date est masquée sur petit écran.
**Erreurs** : aucune.
**Utilisée par** : aucun écran pour l'instant.
**Appelle** : `StatusBadge`.

### `TopBar()`
**Fichier** : `frontend/src/components/ui/TopBar.tsx`
**Rôle** : navigation globale.
**Entrée** : aucune.
**Sortie** : le logo, les liens « Projets » et « Documentation » (dossier `docs/` du dépôt sur GitHub) et le bouton « Nouveau projet ».
**Erreurs** : aucune.
**Utilisée par** : `App`.
**Appelle** : `Button`.

### `Card(props)`
**Fichier** : `frontend/src/components/ui/Card.tsx`
**Rôle** : bloc blanc à bord arrondi.
**Entrée** : `as` (balise, `section` par défaut), `className` pour la mise en page, et les attributs de la balise.
**Sortie** : la balise demandée avec le style de carte.
**Erreurs** : aucune.
**Utilisée par** : `ProjectForm`, `PipelinePanel`, `DeploymentProgress`, `ProjectDetails`, `ProjectNotFound`.
**Appelle** : rien.

### `Callout(props)`
**Fichier** : `frontend/src/components/ui/Callout.tsx`
**Rôle** : encart d'information avec une icône.
**Entrée** : `children`, le texte.
**Sortie** : l'encart.
**Erreurs** : aucune.
**Utilisée par** : `ProjectForm`.
**Appelle** : rien.

### `AlertBanner(props)`
**Fichier** : `frontend/src/components/ui/AlertBanner.tsx`
**Rôle** : bandeau d'erreur, à réutiliser sur l'accueil.
**Entrée** : `title`, `children` (le message) et `action` facultative.
**Sortie** : le bandeau, annoncé comme alerte aux lecteurs d'écran.
**Erreurs** : aucune.
**Utilisée par** : `LoadError`.
**Appelle** : rien.

### `PageHeader(props)`
**Fichier** : `frontend/src/components/ui/PageHeader.tsx`
**Rôle** : en-tête d'une page.
**Entrée** : `title`, `children` (le sous-titre), `breadcrumb` et `badge` facultatifs.
**Sortie** : le fil d'Ariane, le titre, le badge et le sous-titre.
**Erreurs** : aucune.
**Utilisée par** : `HomePage`, `NewProjectPage`, `ProjectPage`.
**Appelle** : `Breadcrumb`.

### `Breadcrumb(props)`
**Fichier** : `frontend/src/components/ui/Breadcrumb.tsx`
**Rôle** : fil d'Ariane qui ramène à la liste des projets.
**Entrée** : `current`, le nom de la page ouverte.
**Sortie** : « Projets / page ouverte ».
**Erreurs** : aucune.
**Utilisée par** : `PageHeader`.
**Appelle** : rien.

### `Page(props)`
**Fichier** : `frontend/src/components/ui/Page.tsx`
**Rôle** : zone centrale d'une page, avec sa largeur et ses marges.
**Entrée** : `children`.
**Sortie** : un `main`.
**Erreurs** : aucune.
**Utilisée par** : `HomePage`, `NewProjectPage`, `ProjectPage`.
**Appelle** : rien.

### `classNames(...names)`
**Fichier** : `frontend/src/components/ui/classNames.ts`
**Rôle** : assemble des noms de classes en ignorant les valeurs fausses.
**Entrée** : des chaînes, `false` ou `undefined`.
**Sortie** : une chaîne.
**Erreurs** : aucune.
**Utilisée par** : les composants qui combinent plusieurs classes.
**Appelle** : rien.
