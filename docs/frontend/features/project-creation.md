# Création de projet

## Vue d'ensemble

L'utilisateur saisit le nom du projet, l'URL de son dépôt Git et, s'il le souhaite, le port de l'application. Le formulaire vérifie les valeurs, envoie la demande puis ouvre la page du projet. La mise en page suit les écrans « 04 · Nouveau projet » et « 05 · erreurs de validation » des maquettes Figma.

**Adresse** : `/projects/new`

**Fichiers** : `frontend/src/pages/NewProjectPage.tsx`, `frontend/src/pages/ProjectPage.tsx`, `frontend/src/projects/ProjectForm.tsx`, `frontend/src/projects/useCreateProject.ts`, `frontend/src/projects/validation.ts`, `frontend/src/components/TextField.tsx`, `frontend/src/components/PipelinePanel.tsx`, `frontend/src/components/StatusBadge.tsx`, `frontend/src/App.css`

**Déroulement** : envoi du formulaire → `validateProjectForm` → `toCreateProjectRequest` → `api.createProject` → redirection vers `/projects/:id`.

## Règles de validation

| Champ | Règle |
|---|---|
| Nom | obligatoire, minuscules, chiffres et tirets, 63 caractères maximum |
| URL du dépôt | obligatoire, URL valide en `http` ou `https` |
| Port | facultatif, entier de 1 à 65535 ; prérempli à 8000 |

## Affichage des erreurs

| Cas | Affichage |
|---|---|
| Valeur refusée avant l'envoi | sous le champ, rien n'est envoyé |
| 422 de l'API | sous le champ désigné par `loc` |
| 400 de l'API | sous le champ nommé dans le message, sinon en haut du formulaire |
| Autre erreur HTTP | en haut du formulaire, avec le code |
| API injoignable | en haut du formulaire |

Les messages des erreurs 400 et 422 sont ceux de l'API, affichés tels quels.

Pendant l'envoi, les champs sont en lecture seule, pour qu'une erreur ne s'applique pas à une valeur modifiée entre-temps. Modifier un champ efface son erreur et celle affichée en haut du formulaire.

Pour voir les erreurs 400 et 422 sans backend, utilise les [valeurs déclencheuses du mode mock](./api-client.md#mode-mock).

La page `/projects/:id` n'affiche pour l'instant que l'identifiant du projet : son contenu fait partie de KAN-52.

## Fonctions

### `NewProjectPage()`
**Fichier** : `frontend/src/pages/NewProjectPage.tsx`
**Rôle** : page de création, avec le formulaire et les étapes du déploiement.
**Entrée** : aucune.
**Sortie** : le fil d'Ariane, le titre, `ProjectForm` et `PipelinePanel`.
**Erreurs** : aucune.
**Utilisée par** : `App`, route `/projects/new`.
**Appelle** : `ProjectForm`, `PipelinePanel`.

### `ProjectForm()`
**Fichier** : `frontend/src/projects/ProjectForm.tsx`
**Rôle** : formulaire de création d'un projet.
**Entrée** : aucune.
**Sortie** : les trois champs, leurs messages et les boutons « Annuler » et « Créer le projet ».
**Erreurs** : affiche les erreurs fournies par `useCreateProject`.
**Utilisée par** : `NewProjectPage`.
**Appelle** : `useCreateProject`, `TextField`.

### `useCreateProject()`
**Fichier** : `frontend/src/projects/useCreateProject.ts`
**Rôle** : regroupe la validation, l'envoi et la redirection.
**Entrée** : aucune.
**Sortie** : `fieldErrors` (`FieldErrors`), `formError`, `isSubmitting`, `submit(values)` et `clearFieldError(field)`.
**Erreurs** : `submit` ne lève pas d'erreur : elles sont placées dans `fieldErrors` ou `formError`.
**Utilisée par** : `ProjectForm`.
**Appelle** : `validateProjectForm`, `toCreateProjectRequest`, `api.createProject`, navigation vers `/projects/:id`.

### `validateProjectForm(values)`
**Fichier** : `frontend/src/projects/validation.ts`
**Rôle** : vérifie les valeurs avant l'envoi.
**Entrée** : `values`, de type `ProjectFormValues`.
**Sortie** : un `FieldErrors`, vide si tout est valide.
**Erreurs** : aucune levée.
**Utilisée par** : `useCreateProject`.
**Appelle** : `nameError`, `repositoryUrlError`, `portError`.

### `toCreateProjectRequest(values)`
**Fichier** : `frontend/src/projects/validation.ts`
**Rôle** : convertit les valeurs du formulaire en corps de requête.
**Entrée** : `values`, de type `ProjectFormValues`, déjà validées.
**Sortie** : un `CreateProjectRequest` ; `port` est omis si le champ est vide.
**Erreurs** : aucune.
**Utilisée par** : `useCreateProject`.
**Appelle** : rien.

### `TextField(props)`
**Fichier** : `frontend/src/components/TextField.tsx`
**Rôle** : champ avec libellé et texte d'aide, remplacé par le message d'erreur.
**Entrée** : `id`, `label`, `helper`, `error` facultatif et les attributs d'un `input`.
**Sortie** : le champ, relié à son message pour les lecteurs d'écran.
**Erreurs** : aucune.
**Utilisée par** : `ProjectForm`.
**Appelle** : rien.

### `PipelinePanel()`
**Fichier** : `frontend/src/components/PipelinePanel.tsx`
**Rôle** : explique les étapes qui suivent la création.
**Entrée** : aucune.
**Sortie** : la liste des cinq étapes.
**Erreurs** : aucune.
**Utilisée par** : `NewProjectPage`.
**Appelle** : `StatusBadge`.

### `StatusBadge(props)`
**Fichier** : `frontend/src/components/StatusBadge.tsx`
**Rôle** : affiche un statut sous forme d'étiquette colorée.
**Entrée** : `status`, un `ProjectStatus` autre que `FAILED`, pas encore nécessaire ici.
**Sortie** : l'étiquette.
**Erreurs** : aucune.
**Utilisée par** : `PipelinePanel`.
**Appelle** : rien.

### `ProjectPage()`
**Fichier** : `frontend/src/pages/ProjectPage.tsx`
**Rôle** : page minimale ouverte après la création.
**Entrée** : `id`, lu dans l'URL.
**Sortie** : le fil d'Ariane et l'identifiant.
**Erreurs** : aucune ; l'existence du projet n'est pas vérifiée.
**Utilisée par** : `App`, route `/projects/:id`.
**Appelle** : rien.

## Internal helpers

- `handleChange(key, field)` (`ProjectForm.tsx`) : enregistre la saisie et efface l'erreur du champ et celle du formulaire.
- `handleSubmit(event)` (`ProjectForm.tsx`) : envoie le formulaire sans recharger la page.
- `toFormError(error)` (`useCreateProject.ts`) : message affiché en haut du formulaire.
- `nameError(name)`, `repositoryUrlError(url)`, `portError(port)` (`validation.ts`) : message d'erreur d'un champ, ou rien.
