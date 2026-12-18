# Client API

## Vue d'ensemble

Le client API permet de créer un projet à partir d'un dépôt Git et de consulter son état. Le [formulaire de création](./project-creation.md) l'utilise.

**Fichiers** : `frontend/src/api/client.ts`, `frontend/src/api/http.ts`, `frontend/src/api/mock.ts`, `frontend/src/api/errors.ts`, `frontend/src/types/instance.ts`, `frontend/src/vite-env.d.ts`, `frontend/vite.config.ts`

**Déroulement** : action de l'utilisateur → `api.createInstance` ou `api.getInstance` → selon `VITE_USE_MOCK`, soit le mock, soit une requête vers `/api/...` relayée au backend par le proxy Vite.

Le reste de l'application importe uniquement `api` et `ApiError` depuis `frontend/src/api/client.ts`.

## Types

Les types sont définis dans `frontend/src/types/instance.ts` et suivent le [contrat de l'API](../../contract/index.md).

| Type | Usage |
|---|---|
| `InstanceStatus` | `QUEUED`, `BUILDING`, `DEPLOYING`, `STARTING`, `READY` ou `FAILED` |
| `Instance` | instance renvoyée par l'API, avec `environment_id` et `project_id` (le projet logique auquel elle appartient), `namespace`, `failed_step` (étape en échec) et `created_at` (date ISO 8601) |
| `CreateInstanceRequest` | données envoyées à la création, `port` étant facultatif |
| `InstancesApi` | les deux fonctions communes aux appels réels et au mock |
| `FieldErrors` | un message par champ de `CreateInstanceRequest` (`InstanceField`) |

## Mode mock

Activé par `VITE_USE_MOCK=true`. Le statut avance d'une étape toutes les 3 secondes.

| Cas | Comportement |
|---|---|
| Cas normal | `QUEUED` → `BUILDING` → `DEPLOYING` → `STARTING` → `READY` |
| Nom contenant `fail` | `QUEUED` → `BUILDING` → `FAILED`, avec l'erreur `Docker build failed` |
| Identifiant inconnu | `ApiError` 404 |
| Nom contenant `invalid` à la création | `ApiError` 422 sur le nom |
| URL contenant `unsupported` à la création | `ApiError` 400 sur l'URL |

`image` est renseignée à partir de `DEPLOYING`, `namespace` à partir de `DEPLOYING`, `url` seulement à `READY`, et `failed_step` vaut `BUILDING` à l'échec. Les projets sont gardés en mémoire : ils disparaissent au rechargement de la page.

## Limites actuelles du backend

Le client appelle les routes canoniques `POST /instances` et `GET /instances/{id}`, et non plus les alias `/projects` que le backend garde seulement comme dépréciés. `POST /instances` répond tout de suite (202) avec l'instance en `QUEUED` : le build et le déploiement continuent côté serveur, et un échec se lit sur l'instance (`FAILED` et son champ `error`), pas dans la réponse du POST. `GET /instances/{id}` renvoie l'état courant de l'instance, avec 404 si l'identifiant est inconnu et 422 s'il est mal formé. Les instances sont persistées par le backend dans PostgreSQL : elles survivent à son redémarrage.

## Fonctions

### `httpApi.createInstance(request)`
**Fichier** : `frontend/src/api/http.ts`
**Rôle** : demande au backend de créer un projet, ce qui lance son déploiement.
**Entrée** : `request`, de type `CreateInstanceRequest`.
**Sortie** : une promesse d'`Instance`.
**Erreurs** : `ApiError` si la réponse HTTP n'est pas un succès (par exemple 400, 422, 500 ou 502) ; `TypeError` si le réseau échoue ; `SyntaxError` si une réponse réussie n'est pas du JSON.
**Utilisée par** : `useCreateProject`, via `api` quand `VITE_USE_MOCK` n'est pas `true`.
**Appelle** : `requestInstance`, `POST /instances`.

### `httpApi.getInstance(id)`
**Fichier** : `frontend/src/api/http.ts`
**Rôle** : récupère l'état courant d'un projet, pour suivre son déploiement.
**Entrée** : `id` (`string`), encodé avant d'être placé dans l'URL.
**Sortie** : une promesse d'`Instance`.
**Erreurs** : `ApiError` si la réponse HTTP n'est pas un succès (404 si le projet n'existe pas, 500) ; `TypeError` si le réseau échoue ; `SyntaxError` si une réponse réussie n'est pas du JSON.
**Utilisée par** : `useProject`, via `api` quand `VITE_USE_MOCK` n'est pas `true`.
**Appelle** : `requestInstance`, `GET /instances/{id}`.

### `mockApi.createInstance(request)`
**Fichier** : `frontend/src/api/mock.ts`
**Rôle** : simule la création d’un projet, pour développer sans backend.
**Entrée** : `request`, de type `CreateInstanceRequest`.
**Sortie** : une promesse d'`Instance` au statut `QUEUED`.
**Erreurs** : `ApiError` 422 ou 400 pour les valeurs déclencheuses ; aucune autre validation.
**Utilisée par** : `useCreateProject`, via `api` quand `VITE_USE_MOCK` vaut `true`.
**Appelle** : `rejectSimulatedInvalidRequest`, `toInstance`, mémoire du navigateur.

### `mockApi.getInstance(id)`
**Fichier** : `frontend/src/api/mock.ts`
**Rôle** : renvoie l'état simulé d'un projet à l'instant de l'appel.
**Entrée** : `id` (`string`).
**Sortie** : une promesse d'`Instance`.
**Erreurs** : `ApiError` 404 si l’identifiant est inconnu.
**Utilisée par** : `useProject`, via `api` quand `VITE_USE_MOCK` vaut `true`.
**Appelle** : `toInstance`, mémoire du navigateur.

### `new ApiError(status, message, fieldErrors)`
**Fichier** : `frontend/src/api/errors.ts`
**Rôle** : représente une réponse en échec de l'API.
**Entrée** : `status` (`number`), `message` (`string`) et `fieldErrors` (`FieldErrors`, vide par défaut).
**Sortie** : une instance d'`Error` nommée `ApiError`.
**Erreurs** : aucune.
**Utilisée par** : `toApiError`, le mock ; réexportée par `frontend/src/api/client.ts`.
**Appelle** : le constructeur d'`Error`.

### `toApiError(status, body, statusText)`
**Fichier** : `frontend/src/api/errors.ts`
**Rôle** : transforme une réponse en échec en `ApiError`, à partir du champ `detail`.
**Entrée** : le code HTTP, le corps brut de la réponse et le texte du statut.
**Sortie** : une `ApiError`, avec des messages par champ pour les 422 et 400.
**Erreurs** : aucune levée ; les entrées de `detail` mal formées sont ignorées. Sans `detail`, le message est le corps en texte brut, sinon (corps vide, HTML ou JSON) le texte du statut ou `HTTP <code>`.
**Utilisée par** : `request`.
**Appelle** : `readDetail`, `fieldErrorsFromList`, `fieldErrorsFromText`.

## Internal helpers

- `requestInstance(path, init)` (`http.ts`) : appelle `request` et met `error` à `null` quand le backend ne l'envoie pas.
- `request(path, init)` (`http.ts`) : appelle `/api` suivi de `path` en JSON et lève l'`ApiError` construite par `toApiError` si la réponse n'est pas un succès.
- `currentStatus(stored)` (`mock.ts`) : calcule le statut atteint d'après le temps écoulé depuis la création.
- `toInstance(id, stored)` (`mock.ts`) : construit l'`Instance` renvoyé par le mock.
- `rejectSimulatedInvalidRequest(request)` (`mock.ts`) : lève les erreurs 422 et 400 simulées.
- `readDetail(body)`, `isValidationDetail(entry)`, `fieldErrorsFromList(details)`, `fieldErrorsFromText(message)` (`errors.ts`) : lisent `detail`, le vérifient et le rattachent aux champs.
- `readText(body, fallbackMessage)`, `isJson(body)` (`errors.ts`) : message tiré d'un corps en texte brut.
