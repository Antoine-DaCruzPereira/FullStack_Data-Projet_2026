# Feature : avis sur les prêts terminés

**Statut** : exemple de référence — à relire et valider par le groupe  
**Auteurs** : à compléter  
**Date** : 2026-12-19

## 1. Le problème

Dans le scénario pédagogique de la séance 6, plusieurs emprunteurs hésitent à emprunter du
matériel à une personne qu'ils ne connaissent pas et les prêteurs ne peuvent pas construire de
réputation à partir des prêts terminés.

## 2. L'hypothèse et la métrique

> Si l'emprunteur peut partager son retour après un prêt terminé et que les futurs emprunteurs
> voient la moyenne et le nombre d'avis, alors ils auront plus confiance dans le matériel proposé.

- **Métrique** : proportion des prêts terminés qui reçoivent un avis.

## 3. Les utilisateurs concernés

- Emprunteur : laisser un avis après le retour du matériel.
- Futur emprunteur : consulter la note moyenne et les commentaires.
- Propriétaire du matériel : clôturer le prêt après sa restitution.

## 4. User stories et critères d'acceptation

### US-01 — Clôturer un prêt

En tant que propriétaire, je veux marquer une réservation active comme terminée afin d'autoriser
un avis après la restitution.

```text
AC-01.1 Given une réservation active de mon matériel
       When je la marque comme terminée
       Then son statut devient terminee

AC-01.2 Given une réservation active qui ne concerne pas mon matériel
       When je tente de la terminer
       Then l'action est refusée

AC-01.3 Given une réservation absente ou déjà terminée
       When je tente de la terminer
       Then l'action est refusée avec un résultat cohérent
```

### US-02 — Laisser un avis

En tant qu'emprunteur, je veux noter un prêt terminé afin de partager mon expérience.

```text
AC-02.1 Given un prêt terminé dont je suis l'emprunteur
       When je soumets une note de 1 à 5 et un commentaire facultatif
       Then l'avis est enregistré

AC-02.2 Given un prêt non terminé, inexistant ou appartenant à un autre emprunteur
       When je tente de laisser un avis
       Then la demande est refusée

AC-02.3 Given un prêt que j'ai déjà noté
       When je soumets un second avis
       Then la demande est refusée

AC-02.4 Given une note inférieure à 1 ou supérieure à 5
       When je soumets l'avis
       Then la validation échoue
```

### US-03 — Consulter la réputation d'un matériel

En tant que visiteur, je veux voir les avis et la moyenne d'un matériel afin de décider si je le
réserve.

```text
AC-03.1 Given un matériel avec des avis
       When je consulte sa fiche
       Then la moyenne et le nombre d'avis sont affichés

AC-03.2 Given un matériel sans avis
       When je consulte sa fiche
       Then aucun avis est affiché et la moyenne est absente
```

## 5. Hors périmètre

- Modifier ou supprimer un avis après publication.
- Noter le prêteur ou l'emprunteur dans les deux sens.
- Modération, signalement et réponse du propriétaire.

## 6. Évaluation technique

| Couche | Impact |
|---|---|
| Base | Table `reviews`, `UNIQUE` sur reservation_id, `CHECK` sur note |
| Métier | Seul l'emprunteur d'une réservation terminée peut noter une fois |
| API | Lecture publique des avis ; création protégée ; erreurs `403`, `404`, `409`, `422` |
| Autorisation | JWT requis pour créer ; identité déterminée par le JWT |
| Frontend | Afficher la réputation, permettre la clôture au propriétaire et l'avis à l'emprunteur |
| Prérequis | Une réservation doit pouvoir passer de `active` à `terminee` |

### Risques

- Un avis ne doit pas exposer d'information personnelle inutile.
- L'unicité doit être garantie en base, pas uniquement par une vérification applicative.
- La moyenne doit éviter un chargement N+1.

### Taille estimée

M : migration, règle de clôture, service d'avis, tests d'autorisation et rendu frontend.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Qui peut clôturer un prêt ? | Emprunteur | Propriétaire du matériel | B : la personne qui prête confirme le retour |
| Qui peut laisser un avis ? | Emprunteur | Les deux parties | A pour garder le MVP simple |
| L'avis est-il modifiable ? | Non | Oui pendant 48 h | A : évite le périmètre de l'historique et de l'anti-abus |
| Moyenne | Calcul à la lecture | Valeur stockée | Calcul à la lecture pour garder une seule source de vérité |

## 8. MVP et itérations

- **MVP** : clôture par le propriétaire, avis unique de 1 à 5 par l'emprunteur, affichage de la
  moyenne et des commentaires.
- **V2** : réponse du propriétaire.
- **Plus tard** : signalement et modération.

## 9. Questions ouvertes

- Le groupe doit valider le scénario utilisateur, les décisions et la mesure du succès avant de
  présenter cette fiche comme sa propre spécification.
