# Cas de test des chevauchements

Les créneaux sont des intervalles semi-ouverts `[date_debut, date_fin)`. Ainsi, un prêt qui se
termine le jour où le suivant commence ne se chevauche pas.

| Cas | Créneau existant | Créneau demandé | Attendu |
|---|---|---|---|
| Avant | 10–15 octobre 2026 | 1–8 octobre 2026 | `201` |
| Jointif avant | 10–15 octobre 2026 | 5–10 octobre 2026 | `201` |
| Chevauchement au début | 10–15 octobre 2026 | 8–12 octobre 2026 | `409` |
| Chevauchement à la fin | 10–15 octobre 2026 | 14–18 octobre 2026 | `409` |
| Englobant | 10–15 octobre 2026 | 8–17 octobre 2026 | `409` |
| Jointif après | 10–15 octobre 2026 | 15–20 octobre 2026 | `201` |
| Après | 10–15 octobre 2026 | 17–20 octobre 2026 | `201` |

Ces cas sont automatisés dans `backend/tests/test_reservations.py`. La suite locale utilise SQLite ;
il reste utile de rejouer les mêmes scénarios sur PostgreSQL après le démarrage Compose.
