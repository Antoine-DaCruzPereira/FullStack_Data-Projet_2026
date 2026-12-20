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

## Utilisation de l'IA

- L'IA sert à accélérer la génération de code et à expliquer les notions ou choix techniques mal
  compris, afin que le groupe puisse affiner ses méthodes.
- Le groupe relit, comprend et valide humainement 100 % du code proposé par l'IA avant son
  intégration. Les tests et les revues aident cette validation, mais ne la remplacent pas.
- L'IA ne prend pas seule les décisions du projet et aucune proposition n'est intégrée sans
  validation humaine.
- Tout rapport d'usage de l'IA décrit ce cadre. Il ne présente jamais une acceptation automatique
  ou une délégation sans validation comme une pratique autorisée. Si une proposition a dépassé le
  cadre, le rapport la décrit comme une erreur détectée et corrigée, et non comme le processus
  normal.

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
