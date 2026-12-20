# GearShare

GearShare est une application web de partage de matériel développée dans le cadre du module
Fullstack Data. Un membre peut publier du matériel, rechercher des annonces, réserver un créneau,
puis laisser un avis après le prêt. Le projet comprend aussi un profil privé, une liste d'attente et
des badges de contribution.

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Démarrage rapide](#démarrage-rapide)
- [Utiliser l'application](#utiliser-lapplication)
- [Architecture et structure](#architecture-et-structure)
- [Configuration](#configuration)
- [Tests](#tests)
- [Développement](#développement)
- [Documentation complémentaire](#documentation-complémentaire)

## Fonctionnalités

- **Catalogue public** : recherche par titre, filtre par tag existant et tranche de prix journalier,
  ainsi que consultation des détails et des avis. Les filtres sont complémentaires à la recherche
  par titre. Le prix maximal proposé dans le curseur correspond au tarif du matériel disponible le
  plus cher.
- **Annonces** : création, modification et suppression par leur propriétaire ; description, tarif,
  disponibilité et tags.
- **Réservations** : réservation d'un créneau libre, annulation et clôture du prêt par le propriétaire.
  Les créneaux qui se chevauchent ne sont pas réservables.
- **Comptes** : inscription et connexion ; les mots de passe sont hachés. Le frontend conserve le
  jeton d'accès dans un cookie `HttpOnly`.
- **Avis** : l'emprunteur peut déposer un avis unique, noté de 1 à 5, après la fin du prêt.
- **Profil privé** : consultation de ses objets partagés, réservations en tant qu'emprunteur,
  inscriptions à la liste d'attente et badges.
- **Liste d'attente** : suivi d'un objet pour des dates précises et alerte visible dans le profil si
  le créneau se libère. L'alerte ne réserve pas l'objet et ne donne pas de priorité.
- **Badges** : quatre badges d'essai accessibles, conservés pour faciliter les tests, ainsi que des
  paliers avancés fondés sur les réservations terminées, les avis et les tags mesurés par
  l'application. Les seuils avancés sont décrits dans la
  [fiche de la fonctionnalité espace membre](docs/features/espace-membre/fiche.md).

## Démarrage rapide

### Prérequis

- Docker Desktop et Docker Compose v2.
- Git, si le projet est cloné depuis son dépôt.

Les commandes suivantes sont à exécuter depuis la racine de ce dépôt, dans le dossier contenant
`docker-compose.yml`.

### Créer la configuration locale

PowerShell :

```powershell
Copy-Item .env.example .env
```

Linux/macOS :

```bash
cp .env.example .env
```

Les identifiants de `.env.example` sont réservés au développement local. Ne réutilisez pas ces
valeurs en production et ne commitez jamais le fichier `.env`.

### Construire et lancer

```bash
docker compose up --build
```

Une fois les services démarrés :

- Application web : <http://localhost:8080>
- Documentation interactive de l'API : <http://localhost:8000/docs>
- État de santé de l'API : <http://localhost:8000/health>

Compose démarre PostgreSQL 17, attend que la base soit prête, applique les migrations Alembic, puis
lance l'API et le frontend. Les données de la base persistent dans le volume `gearshare_data`.

Pour arrêter les services sans supprimer les données :

```bash
docker compose down
```

Pour consulter les logs :

```bash
docker compose logs -f
```

Pour **effacer définitivement les données locales** et recréer la base au prochain démarrage :

```bash
docker compose down -v
```

## Utiliser l'application

1. Créez un compte ou connectez-vous.
2. Publiez une annonce avec un titre, un tarif journalier et, au besoin, des tags.
3. Dans le catalogue, recherchez par titre ; ouvrez **Filtres** pour choisir un tag, un prix
   minimum/maximum ou n'afficher que les objets disponibles.
4. Consultez une annonce et réservez les dates souhaitées. Une réservation qui chevauche une
   réservation active est refusée.
5. Le propriétaire termine le prêt depuis la page de l'annonce. Après cette étape, l'emprunteur peut
   déposer son avis.
6. Dans **Mon profil**, retrouvez vos objets, vos inscriptions à la liste d'attente et vos badges.

La liste d'attente concerne un matériel et une période précise. Si le créneau devient libre, l'alerte
est affichée dans le profil des membres concernés ; chacun doit encore réserver manuellement. Il n'y
a ni réservation automatique, ni notification par e-mail ou push, ni priorité sur les autres membres.

## Architecture et structure

Le projet sépare l'interface web, l'API et la base de données :

```text
.
├── backend/       API FastAPI, modèles SQLAlchemy, règles métier, migrations et tests
├── frontend/      Application FastAPI/Jinja2, client HTTP de l'API et tests
├── docs/          Architecture, décisions techniques et fiches de fonctionnalités
├── docker-compose.yml
└── .env.example
```

- **Backend** : les routers traduisent les requêtes HTTP, les services appliquent les règles métier
  et les repositories accèdent aux données avec SQLAlchemy. PostgreSQL n'est accessible que depuis
  le réseau Compose.
- **Frontend** : les pages HTML sont rendues côté serveur avec Jinja2. Le navigateur n'accède pas
  directement à la base ; les appels à l'API passent par `frontend/app/api_client.py`.
- **Données** : PostgreSQL 17 en exécution, migrations de schéma avec Alembic, montants en
  `NUMERIC(8, 2)`.
- **Authentification** : l'API émet des jetons JWT ; le frontend les transporte dans un cookie
  `HttpOnly` et n'a pas accès au secret de signature.

Les choix détaillés et les règles d'autorisation figurent dans
[docs/architecture.md](docs/architecture.md).

## Configuration

Le fichier `.env.example` donne les variables nécessaires au lancement :

| Variable | Rôle |
|---|---|
| `POSTGRES_USER` | Utilisateur PostgreSQL créé par Compose |
| `POSTGRES_PASSWORD` | Mot de passe PostgreSQL local |
| `POSTGRES_DB` | Nom de la base PostgreSQL |
| `DATABASE_URL` | Adresse de connexion utilisée par le backend |
| `JWT_SECRET` | Secret de signature des jetons JWT |
| `JWT_EXPIRE_MINUTES` | Durée de validité d'un jeton, en minutes |
| `SQL_ECHO` | Active ou non l'affichage des requêtes SQL côté backend |

En local, l'API est exposée sur le port `8000`, le frontend sur `8080` et PostgreSQL reste sur le
réseau Docker Compose. Si les ports web sont déjà occupés, modifiez la partie gauche des
déclarations `ports` dans `docker-compose.yml`.

## Tests

Les tests Python peuvent être lancés indépendamment de Docker avec Python 3.12. Le virtualenv est
créé dans ce dépôt : aucune installation Python dans un dossier parent n'est nécessaire.

### Préparer l'environnement

PowerShell :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt -r frontend\requirements.txt
```

Linux/macOS :

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt -r frontend/requirements.txt
```

### Exécuter les suites

PowerShell, depuis la racine du dépôt :

```powershell
Push-Location backend
..\.venv\Scripts\python.exe -m pytest
Pop-Location

Push-Location frontend
..\.venv\Scripts\python.exe -m pytest
Pop-Location
```

Linux/macOS, depuis la racine du dépôt :

```bash
(cd backend && ../.venv/bin/python -m pytest)
(cd frontend && ../.venv/bin/python -m pytest)
```

Les tests backend utilisent SQLite en mémoire ; ils ne touchent pas aux données PostgreSQL de
l'application. Les suites frontend vérifient les pages et le client HTTP avec des réponses de test.

## Développement

Les fichiers applicatifs sont montés en volume dans Compose et Uvicorn utilise `--reload`. Après une
modification de modèle, créez puis relisez une nouvelle migration :

```bash
docker compose run --rm backend alembic revision --autogenerate -m "description"
docker compose run --rm migrate
```

Ne modifiez pas une migration déjà appliquée à une base partagée. Les décisions de migration sont
documentées dans [docs/choix-migrations.md](docs/choix-migrations.md) et
[docs/review-migrations.md](docs/review-migrations.md).

## Documentation complémentaire

- [Architecture et autorisations](docs/architecture.md)
- [Fonctionnalité espace membre, liste d'attente et badges](docs/features/espace-membre/fiche.md)
- [Usage de l'IA et validation humaine](docs/usage-ia.md)
- [Décisions relatives aux migrations](docs/choix-migrations.md)
