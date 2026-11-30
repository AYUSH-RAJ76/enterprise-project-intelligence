# Testing

Run syntax checks with `python -m compileall backend/app backend/tests` and tests with `pytest backend/tests -q` after installing dependencies. External APIs must be mocked in CI. PostgreSQL/pgvector integration tests should run against an isolated disposable database. Evaluation fixtures are in `backend/evaluation/dataset.json`.

