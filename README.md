# Borrower Risk AI

Predicts each borrower's **3-month Probability of Default (PD)**, ranks active borrowers by risk,
and gives the **top three reasons** (SHAP) behind each prediction, for review by fund managers
and credit teams.

## Repository layout

```
.
├── ml/                     # Person 1: data and ML (installable package: borrower_risk_ml)
│   ├── borrower_risk_ml/
│   │   ├── data/           # PostgreSQL extraction
│   │   ├── labels/         # default-event logic, reconciliation, default_3m label
│   │   ├── snapshots/      # point-in-time borrower snapshots
│   │   ├── features/       # financial, rating, spread, trend, event, missing-data features
│   │   ├── scorecard/      # expert/rule-based risk score
│   │   ├── models/         # Logistic Regression, XGBoost, calibration, comparison
│   │   ├── explain/        # SHAP top-3 reasons
│   │   ├── evaluation/     # metrics and validation
│   │   ├── pipelines/      # build dataset → train → score entrypoints
│   │   └── tracking.py     # MLflow helpers
│   ├── configs/            # YAML: default definition, features, scorecard, training
│   ├── notebooks/          # exploration only; production code lives in the package
│   └── tests/
├── backend/                # Person 2: Flask REST API, DB schema, Alembic, batch scoring
│   ├── app/
│   │   ├── api/            # blueprints: health, borrowers, scoring, risk ranking
│   │   ├── db/models/      # SQLAlchemy models: reference, source factor data, ML tables
│   │   └── services/       # champion model loading, scoring, batch score-all
│   ├── migrations/         # Alembic
│   └── tests/
├── frontend/               # React (Vite) ranked risk table
└── docs/                   # default definition, data dictionary, model card
```

## Pipeline

1. Data collection: borrower, rating, financial and default-event data from PostgreSQL
2. Default definition: business-approved event and `default_3m` label
3. Point-in-time snapshots: only information available on the observation date
4. Feature engineering: financial, rating, spread, trend, event and missing-data features
5. Risk scoring and modelling: expert scorecard, Logistic Regression, XGBoost
6. Evaluation and calibration
7. Explanations: SHAP top three reasons per borrower
8. Storage and presentation: versioned predictions and a ranked borrower risk table

## Getting started

Requires Python 3.12, Node 18+ and PostgreSQL 18.

```bash
cp .env.example .env                 # set DATABASE_* values

python3.12 -m venv .venv && source .venv/bin/activate
pip install -e "ml[dev]" -r backend/requirements.txt
```

### Database

Restore the shared backup (`borrower-risk-mgmt-dump-borrower_risk_management-*.sql`). Despite the `.sql`
extension it is a PostgreSQL custom-format archive, so use `pg_restore`, not `psql -f`:

```bash
createdb borrower_risk_management
pg_restore --no-owner --no-privileges -d borrower_risk_management <path-to-backup-file>
```

This restores the schema, the sample data (50 borrowers x 12 quarters) and the Alembic version.
After pulling new migrations, run `cd backend && alembic upgrade head`.

### Run

```bash
cd backend && flask --app wsgi run --port 8000      # API on :8000
cd frontend && npm install && npm run dev           # UI on :5173
pytest ml/tests backend/tests                       # tests
```

## Working together

- Branch from `main`, open a pull request, and merge after review. Don't push directly to `main`.
- Person 1 (Data & ML) works mainly in `ml/`; Person 2 (Backend & App) in `backend/` and `frontend/`.
- Schema changes go through Alembic only (`alembic revision --autogenerate`). Pull and run
  `alembic upgrade head` before creating a migration, and avoid two people adding migrations at the same time.
- Never commit `.env`.

## Tech stack

PostgreSQL · Python · Pandas · scikit-learn · XGBoost · SHAP · MLflow · Flask · React · Alembic · pytest
