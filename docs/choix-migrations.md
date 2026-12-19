# Choix des migrations

Le projet utilise un service Compose `migrate`, construit avec la même image que le backend.
Celui-ci attend que PostgreSQL soit sain ; le backend attend ensuite que le service de migration
se termine avec succès.

1. Au deuxième `docker compose up`, Alembic compare la version courante à `head` et ne réapplique
   pas les migrations déjà enregistrées.
2. Si une migration échoue, `migrate` termine en erreur ; sa condition `service_completed_successfully`
   empêche le backend de démarrer. Les logs du service donnent l'erreur Alembic.
3. Plusieurs déploiements concurrents peuvent encore lancer plusieurs processus `migrate`. En
   production, il faut un job de déploiement unique ou un verrou de migration.
4. Le service `migrate` ne tourne pas avec `--reload`; seul le backend est rechargé en développement.

Ce choix sépare l'évolution du schéma du démarrage du serveur HTTP. Le comportement Compose reste
à valider en lançant réellement Docker Desktop sur une machine où le moteur est démarré.
