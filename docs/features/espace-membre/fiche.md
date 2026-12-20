# Feature : espace membre, liste d'attente et badges

**Statut** : implémenté — revue et validation du groupe à effectuer  
**Auteurs** : à compléter  
**Date** : 2026-12-19

## 1. Le problème

Quand un créneau est déjà réservé, l'emprunteur reçoit un refus et doit revenir consulter
l'annonce lui-même. De plus, aucune page centrale ne lui permet de suivre ses démarches ou de voir
sa contribution à GearShare.

## 2. L'hypothèse et la métrique

> Si les membres peuvent suivre les créneaux qui les intéressent et voir leurs contributions
> terminées depuis leur profil, ils reviendront plus souvent sur GearShare et participeront
> davantage aux prêts.

- **Métrique** : proportion des inscriptions à la liste d'attente qui aboutissent à une réservation
  dans les sept jours après la libération du créneau ; nombre de membres ayant obtenu au moins un
  badge.

## 3. Les utilisateurs concernés

- Emprunteur : suivre un créneau indisponible, retrouver ses alertes et consulter ses badges.
- Prêteur : contribuer au partage de matériel et voir les badges obtenus grâce aux prêts terminés.

## 4. User stories et critères d'acceptation

### US-01 — Consulter son profil

En tant que membre connecté, je veux disposer d'un profil central afin de retrouver mes badges et
mes inscriptions à la liste d'attente.

```text
AC-01.1 Given un membre connecté
       When il ouvre « Mon profil »
       Then il voit son nom, ses objets partagés et ses sections « Liste d'attente » et « Badges »

AC-01.2 Given un visiteur non connecté
       When il ouvre la page de profil
       Then il est redirigé vers la connexion puis revient au profil après connexion

AC-01.3 Given le profil d'un membre
       When un autre membre consulte les données du profil
       Then il ne peut pas voir les inscriptions privées ni les badges personnels
```

### US-02 — Suivre un créneau indisponible

En tant qu'emprunteur, je veux suivre un matériel pour des dates précises afin d'être averti dans
mon profil si ce créneau se libère.

```text
AC-02.1 Given un créneau qui chevauche une réservation active
       When un membre connecté s'inscrit pour ces dates
       Then son inscription est enregistrée pour ce matériel et cette période

AC-02.2 Given un créneau déjà libre ou un matériel dont je suis propriétaire
       When je tente de m'inscrire
       Then l'inscription est refusée et aucun doublon n'est créé

AC-02.3 Given une inscription active avec le même matériel et les mêmes dates
       When le même membre s'inscrit une seconde fois
       Then la demande est refusée sans créer une seconde inscription

AC-02.4 Given une réservation qui chevauche plusieurs inscriptions
       When elle passe de active à annulee ou terminee
       Then les membres dont toute la période est maintenant libre et dont le matériel est disponible
       voient une alerte dans leur profil

AC-02.5 Given plusieurs membres alertés pour le même créneau
       When ils essaient ensuite de réserver
       Then aucune réservation n'est créée automatiquement et le premier à réserver obtient le créneau

AC-02.6 Given une inscription qui m'appartient
       When je l'annule depuis mon profil
       Then elle disparaît de mes inscriptions actives

AC-02.7 Given une inscription appartenant à un autre membre
       When je tente de la consulter ou de l'annuler
       Then l'accès est refusé

AC-02.8 Given une réservation qui chevauche une de mes inscriptions
       When ma réservation est créée avec succès
       Then l'inscription devenue sans objet est supprimée de ma liste
```

Les alertes sont visibles dans l'application, sur le profil. Le MVP ne promet pas d'email, de
notification push ni de réservation prioritaire.

### US-03 — Obtenir et consulter des badges

En tant que membre, je veux voir les badges correspondant à mes prêts et emprunts terminés afin de
visualiser ma contribution à la communauté.

```text
AC-03.1 Given un membre avec au moins une réservation terminée comme emprunteur ou prêteur
       When les badges sont calculés
       Then il obtient « Première contribution »

AC-03.2 Given un membre ayant terminé trois prêts comme propriétaire du matériel
       When les badges sont calculés
       Then il obtient « Prêteur régulier »

AC-03.3 Given un membre ayant terminé trois emprunts
       When les badges sont calculés
       Then il obtient « Emprunteur régulier »

AC-03.4 Given un membre ayant terminé au moins un prêt et un emprunt
       When les badges sont calculés
       Then il obtient « Polyvalent »

AC-03.5 Given un badge déjà obtenu
       When une réservation terminée déclenche un nouveau calcul
       Then le badge n'est attribué qu'une fois

AC-03.6 Given un membre sans réservation terminée
       When il consulte la section des badges
       Then aucun badge n'est attribué et un état vide est affiché
```

Les réservations annulées ne comptent pas. « Prêteur régulier » et « Emprunteur régulier » sont
calculés à partir du rôle de la personne dans chaque réservation terminée.

Les quatre badges ci-dessus sont conservés comme paliers d'essai accessibles. Les paliers avancés
augmentent les objectifs de volume et ajoutent des critères de diversité ou de qualité, uniquement à
partir des réservations terminées, avis et tags déjà enregistrés par l'application :

| Badge(s) | Critères |
|---|---|
| Prêteur expérimenté ; Pilier du partage | 100 ; 750 prêts terminés |
| Prêteur confirmé | 250 prêts terminés et 150 emprunteurs distincts |
| Emprunteur expérimenté ; Emprunteur confirmé | 100 emprunts auprès de 50 prêteurs distincts ; 250 auprès de 100 prêteurs distincts |
| Réseau de partage | 200 emprunteurs distincts |
| Explorateur de matériel ; Spécialiste d'un univers | 50 tags différents empruntés ; 200 emprunts terminés portant le même tag |
| Prêteur apprécié ; Réputation confirmée ; Confiance durable | 100 / 250 / 500 avis, moyenne minimale de 4,7 / 4,8 / 4,7 sur 5 et 80 / 150 / 250 emprunteurs distincts |
| Sans mauvaise surprise | 2 000 avis, moyenne d'au moins 4,8 sur 5 et aucune note sous 3 |
| Matériel plébiscité ; Catalogue reconnu | 1 / 3 annonces ayant chacune 1 000 avis, une moyenne d'au moins 4,8 sur 5 et 800 emprunteurs distincts |
| Membre engagé | 1 000 prêts et emprunts terminés cumulés |

La moyenne d'avis et les seuils de diversité s'ajoutent aux volumes indiqués : atteindre le seul
nombre de prêts ou d'avis ne suffit donc pas. Ces badges mesurent l'activité constatée sur le site et
ne constituent pas une vérification d'identité ni une garantie de fiabilité. Les critères impossibles
à déduire des données collectées (par exemple l'état du matériel au retour) ne sont pas utilisés.

## 5. Hors périmètre

- Modification du nom, de l'email ou du mot de passe depuis le profil.
- Notifications par email, SMS ou push.
- Réservation automatique, blocage temporaire d'un créneau ou garantie de priorité.
- Points, classement public, récompenses financières et badges administrés par les utilisateurs.
- Réutilisation de noms, personnages ou illustrations Pokémon officiels.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données | Inscriptions à la liste d'attente par membre, matériel et période ; attribution unique des badges |
| Modèle métier | Vérifier les chevauchements existants ; alerter quand une réservation active cesse de bloquer la période ; compter les réservations terminées par rôle |
| API | Écritures et lectures privées limitées au membre authentifié |
| Autorisation | L'identité provient du JWT ; un membre ne peut gérer que ses propres inscriptions et badges |
| Frontend | Ajouter « Mon profil » à la navigation connectée ; afficher et gérer les inscriptions, alertes et badges |
| Prérequis | L'API possède déjà `/auth/me`, les statuts de réservation et la règle de chevauchement |

### 6.2. Risques

- Une alerte n'est pas une réservation : un autre membre peut prendre le créneau avant l'utilisateur alerté.
- Plusieurs réservations peuvent libérer partiellement une période ; il faut vérifier que toute la période demandée est libre.
- Les données du profil sont privées ; les identifiants doivent toujours être dérivés de l'utilisateur authentifié.
- Les badges doivent être idempotents même si plusieurs changements de réservation sont traités.
- Les réservations déjà terminées avant la livraison doivent également contribuer aux badges initiaux.

### 6.3. Taille estimée

L : trois éléments cohérents qui touchent aux migrations, règles métier, permissions, API et
frontend. Le travail est découpé en livraisons reviewables dans le plan.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Période de la liste d'attente | Matériel seul | Matériel et dates exactes | Matériel et dates, pour avertir seulement les personnes dont le créneau est libéré |
| Libération | Réservation automatique | Alerte dans le profil, réservation manuelle | Alerte, plus simple et sans réserver à la place du membre |
| Membres alertés | Un seul avec délai de priorité | Tous ceux dont la période est maintenant libre | Tous, aucune promesse de priorité ; le premier à réserver obtient le créneau |
| Badges | Basés sur des avis | Basés sur les réservations terminées | Réservations terminées, données déjà vérifiées par le flux métier |
| Profil | Tableau de bord privé | Profil public modifiable | Tableau de bord privé, sans édition de compte dans le MVP |

## 8. MVP et itérations suivantes

- **MVP** : page privée « Mon profil », inscriptions avec dates exactes, alertes dans le profil
  lorsque les périodes sont libérées, annulation d'une inscription, les quatre badges d'essai et les
  paliers avancés calculés à partir des données mesurées, y compris l'historique déjà enregistré.
- **V2** : préférences de notification et mécanisme de réservation prioritaire avec délai explicite.
- **Plus tard** : édition du compte, nouveaux badges ou collections visuelles personnalisées.

## 9. Décisions pour le MVP

- Les seuils de trois prêts/emprunts des quatre badges d'essai sont conservés pour les tests ; les
  paliers avancés utilisent les objectifs documentés ci-dessus.
- Les alertes restent informatives et ne garantissent pas la priorité sur le créneau.
