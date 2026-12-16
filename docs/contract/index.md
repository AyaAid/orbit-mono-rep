# Contrat de l'API

## À quoi sert `CONTRACT.md`

[`CONTRACT.md`](./CONTRACT.md) est le document, écrit côté backend, qui fixe ce que le frontend et le backend se promettent :

- les appels canoniques `POST /instances` et `GET /instances/{id}` ainsi que les anciens alias `/projects` ;
- la hiérarchie `Project → Environment → Instance` et les champs renvoyés par l'API ;
- les 6 statuts d'une instance : `QUEUED`, `BUILDING`, `DEPLOYING`, `STARTING`, `READY`, `FAILED` ;
- les codes d'erreur HTTP et les règles de validation des identifiants ;
- la façon dont les modules internes du backend (`main`, `build`, `deployment`) se parlent ;
- qui s'occupe de quoi (P1 à P5).

Le frontend s'y réfère pour ses types : voir le [client API](../frontend/features/api-client.md).

## Comportement actuel

Le contrat décrit le comportement actuellement implémenté :

| Sujet | Comportement |
|---|---|
| Création | `POST /instances` attend la fin du build et du déploiement avant de répondre |
| Statuts | Les six statuts sont suivis et persistés dans PostgreSQL |
| Lecture | `GET /instances/{id}` renvoie l'état sauvegardé de l'instance |
| Échecs | L'état `FAILED` et l'erreur sont sauvegardés; la création répond `502` |
| URL | Adresse locale via `kubectl port-forward` |
| Secrets | Les identifiants de `repository_url` sont masqués (`***@`) dans les réponses |

Les chemins `/projects` restent disponibles comme alias dépréciés pour le
frontend existant. Voir aussi `backend/README.md` pour la documentation backend.

## Modifier le contrat

Un changement de `CONTRACT.md` touche toute l'équipe : il passe par une PR relue par les personnes concernées (backend, déploiement et frontend), et le frontend adapte ses types et son mock dans la foulée.
