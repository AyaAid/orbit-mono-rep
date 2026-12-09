# Contrat de l'API

## À quoi sert `CONTRACT.md`

[`CONTRACT.md`](./CONTRACT.md) est le document, écrit côté backend, qui fixe ce que le frontend et le backend se promettent :

- les deux appels de l'API, `POST /projects` et `GET /projects/{id}`, avec leurs champs ;
- les 6 statuts d'un projet : `QUEUED`, `BUILDING`, `DEPLOYING`, `STARTING`, `READY`, `FAILED` ;
- les codes d'erreur HTTP : 400, 404, 422 et 500 ;
- la façon dont les modules internes du backend (`main`, `build`, `deployment`) se parlent ;
- qui s'occupe de quoi (P1 à P5).

Le frontend s'y réfère pour ses types : voir le [client API](../frontend/features/api-client.md).

## Cible et état actuel

Le contrat décrit l'API **visée**. Le backend actuel est un prototype plus petit : l'encadré en tête de `CONTRACT.md` le précise.

| Sujet | Contrat | Backend actuel |
|---|---|---|
| Création | `201` immédiat au statut `QUEUED`, déploiement en tâche de fond | la requête reste ouverte jusqu'à la fin du déploiement |
| Statuts | 6 statuts | seulement `READY` |
| `GET /projects/{id}` | présent | absent |
| Échecs | statut `FAILED` et champ `error` | réponse HTTP `502` |
| URL | `https://<id>.paas.local` | adresse locale via `kubectl port-forward` |

Source de l'état actuel : `backend/README.md`. Cette page est à mettre à jour quand le backend se rapproche du contrat.

## Modifier le contrat

Un changement de `CONTRACT.md` touche toute l'équipe : il passe par une PR relue par les personnes concernées (backend, déploiement et frontend), et le frontend adapte ses types et son mock dans la foulée.
