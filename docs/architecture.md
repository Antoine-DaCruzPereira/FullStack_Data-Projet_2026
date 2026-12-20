# Décisions d'architecture de départ

- Le frontend est une application FastAPI séparée, avec rendu Jinja2 et aucun accès à la base.
- Le backend utilise les couches `router → service → repository → SQLAlchemy`.
- La recherche publique par titre est distincte des filtres complémentaires par tag existant et
  tranche de tarif journalier ; les options de filtre fournissent les tags liés aux annonces et le
  tarif maximal actuellement disponible. Le frontend présente la recherche au-dessus d'un panneau
  de filtres repliable, avec des champs numériques et un curseur de prix à deux poignées synchronisées.
- `get_db` est la frontière transactionnelle : commit après succès, rollback sur exception.
- Les migrations sont appliquées par un service Compose `migrate` qui doit réussir avant le backend.
- Les montants utilisent `NUMERIC(8, 2)` et les horodatages `TIMESTAMPTZ`.
- Les règles d'intégrité simples (dates, tarif, statut, tags, unicité d'un avis) sont des contraintes
  nommées en base.
- Les chevauchements sont détectés dans `ReservationService` par
  `date_debut_existante < date_fin_demandee AND date_fin_existante > date_debut_demandee`.
  Les créneaux jointifs sont donc autorisés. Ce socle ne possède pas de contrainte PostgreSQL
  d'exclusion : deux créations concurrentes peuvent théoriquement passer la vérification à la fois.
  Une contrainte d'exclusion est une évolution possible si cette garantie devient nécessaire.
- Le JWT est signé en HS256 et expire après 60 minutes par défaut. Le frontend ne le décode pas :
  il le transporte dans un cookie `HttpOnly`, sans stocker le secret.

## Autorisations

| Action | Autorisation |
|---|---|
| Lire le catalogue et les avis | Public |
| Créer du matériel | Utilisateur connecté ; propriétaire pris depuis le JWT |
| Modifier ou supprimer du matériel | Propriétaire de l'annonce |
| Créer une réservation | Utilisateur connecté, pas le propriétaire de l'annonce |
| Voir une réservation | Emprunteur ou propriétaire du matériel |
| Annuler une réservation active | Emprunteur ou propriétaire du matériel |
| Terminer un prêt actif | Propriétaire du matériel |
| Laisser un avis | Emprunteur, après terminaison, une seule fois |
