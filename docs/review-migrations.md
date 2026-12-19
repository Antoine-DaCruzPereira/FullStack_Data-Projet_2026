# Notes sur les migrations et la review

- Le schéma initial est versionné dans `backend/alembic/versions/20261219_0001_initial.py`.
- Les tables `reviews`, `tags` et `item_tags` sont incluses dès cette migration du socle.
- La migration descend dans l'ordre inverse de création ; elle ne contient pas de migration de données.
- La traduction des erreurs métier est centralisée dans `backend/app/main.py`.
- Les relations `Item.owner` et `Item.tags` sont chargées explicitement dans le repository de liste.
  L'agrégat des avis est calculé par sous-requêtes SQL, et non par une boucle Python sur les items.
- Les chiffres avant/après chargement ne sont pas consignés ici : ils doivent être mesurés avec
  `SQL_ECHO=true` sur PostgreSQL et une base contenant plusieurs dizaines d'items.

Avant de partager une évolution, relire chaque migration générée, son `downgrade()` et l'impact sur
les données déjà présentes.
