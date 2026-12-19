# Plan de référence — avis sur les prêts terminés

**Fiche** : [fiche.md](fiche.md)  
**Statut** : exemple préparé avec le socle ; validation et découpage en PR à faire par le groupe.

> Le modèle et la table `reviews` sont déjà inclus dans la migration initiale de ce socle.
> Ce plan illustre le découpage à utiliser pour une feature future ou pour rejouer la démarche
> sur une branche dédiée ; il ne faut pas appliquer l'étape de migration telle quelle à cette base.

## 1. Périmètre

- User stories : US-01, US-02, US-03.
- Hors plan : modification, notation bidirectionnelle, modération.

## 2. Décisions

- Le propriétaire clôture une réservation active avec `PATCH /reservations/{id}`.
- L'emprunteur est déterminé par le JWT ; aucun identifiant d'auteur n'est accepté dans le corps.
- L'unicité et la borne de note sont garanties par contraintes en base.
- Le chevauchement de réservations reste traité par le service dans ce socle.

## 3. Étapes possibles pour une implémentation pilotée par PR

### Étape 1 — Migration et modèles d'avis

- **Objectif** : stocker les avis avec contraintes d'unicité et de note.
- **Fichiers** : modèles, migration Alembic, schémas de lecture/création.
- **Tests** : note hors bornes et avis doublon refusés en base.
- **Critères** : base de US-02.
- **Vérification** : migration up puis down puis up, tests modèles.

### Étape 2 — Clôture et règles de service

- **Objectif** : permettre au propriétaire de terminer un prêt actif.
- **Fichiers** : repository, service, exception domaine, tests service.
- **Tests** : propriétaire autorisé, autre utilisateur refusé, statut inactif refusé.
- **Critères** : US-01.
- **Vérification** : `docker compose run --rm backend pytest -k reservation`.

### Étape 3 — API de création et lecture des avis

- **Objectif** : exposer la création contrôlée et la lecture publique.
- **Fichiers** : router et schémas d'avis, tests API.
- **Tests** : auteur, prêt terminé, doublon, note et utilisateur anonyme.
- **Critères** : AC-02.1 à AC-02.4.
- **Vérification** : `docker compose run --rm backend pytest -k review`.

### Étape 4 — Interface et agrégat

- **Objectif** : montrer avis et moyenne et proposer le formulaire à l'emprunteur concerné.
- **Fichiers** : repository items, client API et templates.
- **Tests** : moyenne, absence d'avis, formulaire de publication.
- **Critères** : US-03.
- **Vérification** : parcours navigateur sur un prêt terminé.

## 4. Traçabilité

| Critère | Test attendu | Étape |
|---|---|---|
| AC-01.1 | propriétaire termine un prêt actif | 2 |
| AC-01.2 | autre utilisateur reçoit `403` | 2 |
| AC-01.3 | statut absent/inactif refusé | 2 |
| AC-02.1 | avis valide enregistré | 3 |
| AC-02.2 | prêt invalide ou autre emprunteur refusé | 3 |
| AC-02.3 | second avis refusé | 1, 3 |
| AC-02.4 | note hors bornes refusée | 1, 3 |
| AC-03.1 | moyenne et avis affichés | 4 |
| AC-03.2 | matériel sans avis affiché | 4 |

## 5. Migration et retour arrière

La migration est réversible. Le `downgrade` supprime les avis : avant de l'exécuter sur une base
avec données, il faut accepter explicitement la perte des avis ou en exporter une sauvegarde.

## 6. Recette manuelle

1. Créer deux comptes, publier un item et le réserver avec l'autre compte.
2. Vérifier que seul le propriétaire peut terminer la réservation.
3. Laisser un avis comme emprunteur, puis vérifier la moyenne sur le catalogue.
4. Retenter le même avis et vérifier le conflit.
