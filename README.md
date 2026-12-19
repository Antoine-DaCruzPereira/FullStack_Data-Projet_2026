# GearShare

Socle de l'application du module Fullstack Data : API FastAPI, PostgreSQL, frontend HTML rendu
côté serveur, authentification JWT, avis après un prêt terminé, espace membre, liste d'attente et
badges de contribution. Le projet reste fidèle au sujet GearShare ; les fonctionnalités
personnalisées du groupe pourront être ajoutées ensuite.

## Démarrer

Prérequis : Docker Desktop avec Compose v2.

PowerShell :

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Linux/macOS :

```bash
cp .env.example .env
docker compose up --build
```

Après le démarrage :

- Frontend : <http://localhost:8080>
- API et OpenAPI : <http://localhost:8000/docs>
- Santé API : <http://localhost:8000/health>

Compose démarre PostgreSQL 17, attend son healthcheck, applique les migrations Alembic dans le
service `migrate`, puis démarre le backend et le frontend. Les données persistent dans le volume
`gearshare_data`. `docker compose down -v` supprime ce volume et toutes les données.

Les valeurs de `.env.example` sont factices pour le développement local. Ne les utilisez pas en
production et ne commitez jamais `.env`.

## Tester

Pour les tests locaux, utilisez le `.venv` Python 3.12 situé à la racine du dépôt de cours et
installez les dépendances des deux applications :

```powershell
..\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt -r frontend\requirements.txt
```

Tests backend dans Docker :

```bash
docker compose run --rm backend pytest
```

Tests du client API frontend avec le `.venv` racine, depuis `Projet` :

```powershell
Push-Location frontend
..\..\.venv\Scripts\python.exe -m pytest tests
Pop-Location
```

Les tests backend utilisent SQLite en mémoire pour rester rapides et ne jamais toucher aux données
de développement. La base réellement utilisée par l'application est PostgreSQL.

## Fonctionnalités du socle

- Catalogue public du matériel : recherche, disponibilité, pagination et détails.
- CRUD des annonces, tags, validation des données et contrôle de propriété.
- Réservations avec contrôle des créneaux, annulation et clôture par le prêteur.
- Inscription, connexion JWT, mots de passe hachés et cookie `HttpOnly` côté frontend.
- Avis uniques par réservation terminée, note de 1 à 5 et agrégat affiché sur le matériel.
- Profil privé avec les objets partagés par le membre, suivi des créneaux indisponibles, alertes de disponibilité et annulation du suivi.
- Badges de contribution calculés à partir des prêts et emprunts terminés.
- Pages HTML pour le catalogue, les annonces, les réservations, le profil, l'inscription et la connexion.

Le backend est découpé en routers, services et repositories. Le frontend ne contacte le backend
qu'au travers de `frontend/app/api_client.py` ; il ne possède ni accès SQL ni secret JWT.

## Développement

Les applications sont montées en volume dans Compose et Uvicorn tourne avec `--reload`. Après une
modification d'un modèle, ajoutez et relisez une migration Alembic, puis appliquez-la :

```bash
docker compose run --rm backend alembic revision --autogenerate -m "description"
docker compose run --rm migrate
```

Ne modifiez pas une migration déjà appliquée à une base partagée. Les décisions de migration,
les règles d'autorisation et le workflow agent sont documentés dans `docs/` et `AGENTS.md`.
