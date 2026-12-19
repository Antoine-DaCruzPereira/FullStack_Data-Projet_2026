# Checklist de review des couches

Cette checklist est un point de départ pour les revues du groupe. Elle ne remplace pas une review
par un autre membre sur le diff d'une branche.

| Point de contrôle | État à vérifier |
|---|---|
| Aucun SQL ni requête SQLAlchemy dans les routers | À vérifier à chaque PR |
| Aucune `HTTPException` dans les services | À vérifier à chaque PR |
| Aucun `commit()` dans les repositories | À vérifier à chaque PR |
| `response_model` déclaré pour les routes JSON | À vérifier à chaque PR |
| Schémas de lecture sans champs secrets | À vérifier à chaque PR |
| Règles de propriété contrôlées dans les services | À vérifier à chaque PR |
| Tests couvrant les cas nominaux et les refus | À vérifier à chaque PR |
| Migration relue, nommée et réversible | À vérifier à chaque PR |

Pour chaque revue réelle, consignez le commit examiné, les défauts trouvés, les corrections et les
points vérifiés sans défaut.
