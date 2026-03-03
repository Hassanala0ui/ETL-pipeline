# Data Mapping — ETL Pipeline USD/CAD

## Sources de données

| Source | Type | Description |
|---|---|---|
| API Banque du Canada | REST JSON | Taux de change FXUSDCAD depuis 2020 |
| Expenses.xlsx | Excel | Dépenses en USD par date |

## Cartographie des champs

| Champ source | Table/Fichier source | Transformation | Champ cible | Table cible |
|---|---|---|---|---|
| `d` | API JSON | `strptime('%Y-%m-%d')` | `dates` | `expenses_staging` |
| `FXUSDCAD.v` | API JSON | `Decimal()` | `rate` | `expenses_staging` |
| `USD` | Expenses.xlsx | Aucune | `usd` | `expenses_staging` |
| `USD * rate` | Calculé | Multiplication décimale | `cad` | `expenses_staging` |
| `usd` | expenses_staging | Seuils: >1000/500 | `categorie` | `expenses_cleaned` |

## Flux de données

```
API Banque du Canada ──┐
                       ├──► [Python ETL] ──► expenses_staging ──► [PL/SQL] ──► expenses_cleaned
Expenses.xlsx ─────────┘                                                              │
                                                                                      ▼
                                                                           v_monthly_expenses
                                                                           v_high_expenses
```

## Tables Oracle

### `expenses_staging`
Table temporaire recevant les données brutes avant transformation.

### `expenses_cleaned`
Table finale enrichie avec catégorisation et horodatage de chargement.

### Vues
- **`v_monthly_expenses`** : agrégation mensuelle par catégorie (pour équipes exploitation)
- **`v_high_expenses`** : filtre sur les dépenses élevées (> 1000 USD)
