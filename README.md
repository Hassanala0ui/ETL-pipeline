# ETL Pipeline — Dépenses USD/CAD avec Oracle & Python

Pipeline ETL complet extrayant des données financières depuis une API REST et un fichier Excel,
les transformant via Python et PL/SQL, puis les chargeant dans une base Oracle.

## Architecture

```
etl-pipeline/
├── README.md
├── data_mapping.md        ← Cartographie des données
├── etl_pipeline.py        ← Script ETL principal
├── sql/
│   ├── create_tables.sql  ← DDL des tables Oracle
│   ├── procedures.sql     ← Procédures PL/SQL
│   └── views.sql          ← Vues pour l'exploitation
├── Expenses.xlsx
└── requirements.txt
```

## Stack technique

- **Python** : `petl`, `oracledb`, `requests`
- **Oracle Database** : tables, procédures stockées PL/SQL, vues
- **ETL** : Extract (API + Excel) → Transform (Python + PL/SQL) → Load (Oracle)

## Installation

```bash
pip install -r requirements.txt
```

## Utilisation

1. Configurer les credentials Oracle dans `etl_pipeline.py`
2. Exécuter les DDL : `create_tables.sql` puis `procedures.sql` puis `views.sql`
3. Lancer le pipeline :

```bash
python etl_pipeline.py
```

## Logs attendus

```
2026-03-03 [INFO] Extraction des taux de change...
2026-03-03 [INFO] 1500 taux de change extraits.
2026-03-03 [INFO] 42 lignes après transformation.
2026-03-03 [INFO] 42 lignes insérées dans le staging.
2026-03-03 [INFO] Pipeline ETL exécuté avec succès 
```
