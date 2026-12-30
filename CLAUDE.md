# FileQuery

Upload documents into a project and ask questions about them; answers cite the passages they came from. See [README.md](README.md) for the architecture and key decisions.

## Layout

- `backend/`: FastAPI, SQLAlchemy 2.0, PostgreSQL with pgvector, Python 3.14. Code lives in `backend/src/features/<feature>/` as `*_model.py`, `*_schema.py`, `*_service.py` and `*_routes.py`. Migrations are in `backend/alembic/versions/`.
- `backend/src/file_embedding_worker.py`: the SQS/Lambda worker that extracts, chunks and embeds uploads.
- `frontend/`: Next.js, TypeScript, Tailwind and shadcn/ui. Feature code lives in `frontend/features/<feature>/`. Read [frontend/AGENTS.md](frontend/AGENTS.md) before changing frontend code: this Next.js version differs from older ones.
- `docs/`: the audit (`docs/audit/`), specs (`docs/specs/`) and feature ideas.

## Commands

```bash
make test-db-up          # throwaway Postgres + pgvector on localhost:5433
make test-backend        # all backend tests
make test-backend-unit   # unit tests only, no database
make test-rag-eval       # RAG evaluation set
make test-frontend       # vitest
make test-e2e            # Playwright
make lint typecheck
make test-db-down
```

The backend virtualenv is `backend/venv`. Format Python with `venv/bin/ruff format` from `backend/`.

## Tests

- Tests never call AWS or any AI service. S3, SQS and Bedrock are replaced by the fakes in `backend/tests/fakes.py`.
- Tests only run against a database on localhost whose name ends in `_test`. Never point them at the database in `backend/.env`.
- Mark backend tests `unit`, `integration` or `rag_eval` (`backend/pytest.ini`).
- A retrieval change needs a case in `backend/tests/data/rag_eval.json` and, if new, a fact in `backend/tests/data/rag_corpus/`.
- `xfail(strict=True)` marks known bugs. When a fix makes one pass, remove the marker.

## Conventions

- Demo users are read-only: guard every mutating route with `@block_demo` (`backend/src/features/demo/demo_guard.py`). Decorator order is `@router.<method>`, then `@limiter.limit`, then `@block_demo`.
- Every query is scoped to the signed-in user's projects.
- Schema changes go through a new Alembic migration. Never edit an applied one.
- lefthook runs Gitleaks, Ruff, ESLint and a Conventional Commit check on every commit (`lefthook.yml`). Run `lefthook install` once per clone.
- Commit subjects follow `type(scope): summary` with a lowercase scope.
