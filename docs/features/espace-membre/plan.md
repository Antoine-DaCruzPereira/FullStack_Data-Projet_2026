# Plan d'implémentation — espace membre

**Fiche** : [fiche.md](fiche.md)  
**Statut** : implémenté et testé localement — revue et PR à effectuer

## 1. Rappel du périmètre

- User stories : US-01 profil, US-02 liste d'attente, US-03 badges.
- Hors plan : édition de compte, email/push, réservation prioritaire, classement public.

## 2. Décisions retenues

- Une inscription porte sur un matériel et une période précise.
- L'alerte est une information dans le profil ; l'utilisateur réserve ensuite manuellement.
- Tous les membres dont la période devient libre sont alertés ; aucune priorité de réservation n'est
  promise.
- Les paliers d'essai restent accessibles ; les nouveaux paliers s'appuient uniquement sur les
  réservations `terminee`, les avis et les tags déjà mesurés par l'application.
- Les routes privées utilisent l'identité du JWT et ne prennent pas d'identifiant utilisateur dans
  le corps pour choisir le propriétaire des données.
- Livrer le changement en trois PR : profil, liste d'attente, badges ; chacune doit laisser
  l'application utilisable.

## 3. Étapes

### Étape 1 — Profil privé et navigation

- **Objectif** : fournir une page centrale accessible depuis chaque page lorsque le membre est connecté.
- **Fichiers touchés** : router frontend, `base.html`, template du profil et tests frontend.
- **Changements** : afficher les données retournées par `/auth/me` et les objets du membre courant ;
  créer les sections et états vides « Objets partagés », « Liste d'attente » et « Badges » ; rediriger
  le visiteur vers la connexion ; ne pas ajouter d'édition de compte.
- **Tests à écrire** : accès connecté, redirection anonyme avec retour vers `/profil`, absence de données
  d'un autre compte.
- **Critères d'acceptation couverts** : AC-01.1 à AC-01.3.
- **Vérification** : tests ciblés frontend et parcours dans le navigateur.

### Étape 2 — Modèle et inscription à la liste d'attente

- **Objectif** : enregistrer et gérer une inscription unique par membre, matériel et période.
- **Fichiers touchés** : modèle, repository, service, schémas, router API, migration Alembic et tests.
- **Changements** : ajouter les contraintes de période et d'unicité ; vérifier que le matériel existe,
  que le membre n'en est pas propriétaire et qu'une réservation active chevauche actuellement la période ;
  exposer lecture, inscription et annulation limités au membre courant.
- **Tests à écrire** : période valide, matériel absent, période déjà libre, propriétaire, doublon,
  utilisateur anonyme et tentative de lire/annuler l'inscription d'autrui.
- **Critères d'acceptation couverts** : AC-02.1 à AC-02.3, AC-02.6 et AC-02.7.
- **Vérification** : tests API sur SQLite, puis migration `upgrade` et `downgrade` sur une base de test.

### Étape 3 — Détecter la libération d'un créneau

- **Objectif** : signaler les périodes qui deviennent entièrement libres après une réservation terminée
  ou annulée.
- **Fichiers touchés** : repository de liste d'attente, schéma de réponse et tests backend.
- **Changements** : calculer à la lecture si le matériel est disponible et si aucune réservation active ne
  chevauche toute la période demandée ; afficher alors une alerte dans le profil. Le calcul à la lecture
  couvre aussi une nouvelle réservation qui reprend le créneau ou un changement de disponibilité, sans
  tâche planifiée ni réservation automatique.
- **Tests à écrire** : période libérée, période encore partiellement occupée, matériel indisponible,
  plusieurs membres alertés et opération répétée sans doublons.
- **Critères d'acceptation couverts** : AC-02.4 et AC-02.5.
- **Vérification** : tests de service et d'API ; confirmer qu'une collision ultérieure reste gérée par
  le `409` de réservation existant.

### Étape 4 — Parcours frontend de la liste d'attente

- **Objectif** : permettre de s'inscrire après le refus d'une réservation et gérer les inscriptions sur
  le profil.
- **Fichiers touchés** : client API frontend, route de détail matériel, profil et templates associés.
- **Changements** : présenter l'action « Suivre ce créneau » pour les dates demandées après un conflit ;
  afficher les statuts dans le profil ; permettre l'annulation ; garder les dates lors du retour au
  formulaire ; supprimer une inscription qui chevauche une réservation créée avec succès par ce membre.
- **Tests à écrire** : conflit puis inscription, alerte visible, annulation, retrait après réservation
  réussie et erreurs API rendues sans masquer leur cause.
- **Critères d'acceptation couverts** : AC-02.1, AC-02.4, AC-02.6 et AC-02.8.
- **Vérification** : parcours navigateur avec deux comptes et un créneau partagé.

### Étape 5 — Calcul et attribution des badges

- **Objectif** : attribuer une seule fois les badges fondés sur les prêts et emprunts terminés.
- **Fichiers touchés** : modèles, repository, service de badges, router/schémas API, migration Alembic et
  tests backend.
- **Changements** : conserver les quatre badges d'essai ; ajouter les paliers avancés de volume,
  diversité, avis et tags ; calculer les métriques par rôle ; attribuer les badges déjà mérités par
  l'historique existant ; garantir l'idempotence avec une contrainte unique.
- **Tests à écrire** : seuils à zéro et au seuil, seuil x10, rôles séparés, partenaires distincts,
  moyenne et minimum des avis, annulation exclue, tags, réservations historiques, doublon
  d'attribution et accès aux seules données du membre courant.
- **Critères d'acceptation couverts** : AC-03.1 à AC-03.6.
- **Vérification** : tests de service/API et migration `upgrade`/`downgrade` sur une base de test.

### Étape 6 — Afficher les badges et leur progression

- **Objectif** : présenter la collection et la progression sur le profil.
- **Fichiers touchés** : client API frontend, router de profil, templates/CSS et tests frontend.
- **Changements** : afficher les badges obtenus, une description et la progression vers le prochain
  seuil ; présenter un état vide si aucune réservation n'est terminée.
- **Tests à écrire** : profil sans badge, profil avec chaque rôle et progression correcte.
- **Critères d'acceptation couverts** : AC-03.1 à AC-03.6.
- **Vérification** : tests frontend et recette dans le navigateur après un prêt terminé.

## 4. Traçabilité critères → tests

| Critère | Test attendu | Étape |
|---|---|---|
| AC-01.1 à AC-01.3 | profil connecté, anonyme et cloisonnement des données | 1 |
| AC-02.1 à AC-02.3 | inscription valide, période libre/propriétaire et doublon | 2 |
| AC-02.4 à AC-02.5 | libération partielle/totale et alerte manuelle | 3, 4 |
| AC-02.6 à AC-02.7 | annulation personnelle et refus pour un autre membre | 2, 4 |
| AC-02.8 | retrait d'une inscription chevauchante après réservation réussie | 4 |
| AC-03.1 à AC-03.6 | rôles, seuils, état vide et attribution unique | 5, 6 |

## 5. Migration et retour arrière

Prévoir des migrations séparées pour la liste d'attente et les attributions de badges afin que chaque
PR puisse être revue indépendamment. Les migrations peuvent supprimer les tables ajoutées, mais cela
efface les inscriptions et badges déjà enregistrés : sauvegarder la base avant tout `downgrade` sur une
base contenant des données à conserver.

## 6. Recette manuelle

1. Créer deux comptes ; avec le premier, publier un matériel ; avec le second, tenter des dates déjà
   réservées et rejoindre la liste d'attente.
2. Depuis le profil du second compte, vérifier la période et annuler l'inscription.
3. Recréer l'inscription, annuler ou terminer la réservation bloquante et vérifier l'alerte dans le
   profil.
4. Réserver manuellement depuis l'annonce ; vérifier qu'une réservation concurrente reçoit toujours
   un conflit normal.
5. Terminer un prêt comme propriétaire ; vérifier les badges du prêteur et de l'emprunteur, puis
   répéter la lecture pour confirmer qu'ils ne sont pas attribués deux fois.
