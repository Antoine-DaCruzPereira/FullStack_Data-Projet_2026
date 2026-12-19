# GearShare — instructions du projet

## Stack et structure

- Python 3.12, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL 17, pytest.
- `backend/` : `routers/` traduit HTTP, `services/` contient les règles métier,
  `repositories/` contient l'accès SQLAlchemy, `models/` décrit la base, `schemas/`
  décrit les contrats Pydantic.
- `frontend/` est une application FastAPI distincte avec Jinja2. Tous les appels HTTP au
  backend passent par `frontend/app/api_client.py`.
- PostgreSQL n'est accessible qu'au backend sur le réseau Docker Compose.

## Commandes

- Démarrage : copier `.env.example` vers `.env`, puis `docker compose up --build`.
- Tests : `docker compose run --rm backend pytest`.
- Nouvelle migration : `docker compose run --rm backend alembic revision --autogenerate -m "..."`.
- Application : `docker compose run --rm migrate`.

## Conventions

- La logique métier reste dans les services ; les repositories ne font jamais `commit()`.
- La dépendance `get_db` gère la transaction et ferme chaque session.
- Les schémas de réponse ne doivent jamais exposer `password_hash`.
- L'identité et la propriété viennent de l'utilisateur authentifié, jamais du corps de requête.
- Les routes d'écriture retournent des codes HTTP explicites ; les erreurs métier sont traduites
  dans `backend/app/main.py`.
- Ajoutez des tests nominaux et négatifs pour chaque critère d'acceptation.
- N+1 évités par chargement explicite des relations et agrégats SQL.

## Sécurité et migrations

- Aucun secret, jeton ou `.env` dans le dépôt. Le frontend ne reçoit pas `JWT_SECRET`.
- Ne modifiez jamais une migration appliquée ; ajoutez une migration réversible.
- Les vérifications de réservation et de propriété restent côté backend.
- Le chevauchement est contrôlé par le service avec des bornes semi-ouvertes `[début, fin)`.
  La limite de concurrence de cette approche est notée dans `docs/architecture.md`.
- N'ajoutez pas de dépendance sans expliquer le besoin dans la fiche de la feature.
