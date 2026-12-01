# deckbyte-learn-api

Backend API for **learn.deckbyte.in**, a small course-selling site.

Students pay via UPI, sign in with Google, and an admin unlocks the course for
their email. Videos are streamed from Bunny Stream with signed URLs.

- Live: https://learn-api.deckbyte.in/health
- Stack: FastAPI, SQLAlchemy 2.0 (async, asyncpg), Alembic, PostgreSQL 17, uv, Docker

## Project layout

```
src/deckbyte_learn_api/
  main.py        FastAPI app, includes routers
  config.py      Settings read from .env (pydantic-settings)
  database.py    async engine, SessionLocal, Base, get_session
  health.py      /health router
  models/        User, Course, Lesson, Enrollment
alembic/         migrations (env.py wires settings + Base.metadata)
docker-compose.yml        base (web + db)
docker-compose.dev.yml    dev: hot reload, ports 8002 and 5433
docker-compose.prod.yml   prod: joins the external proxy-network
```

Data model: a `Course` has many `Lesson`s (ordered by `position`). An
`Enrollment` links a `User` to a `Course`; access exists when the row exists
and `is_active` is true.

## Local setup

```bash
cp .env.example .env     # then edit values
uv sync                  # install dependencies into .venv
docker compose up -d --build
```

- API: http://127.0.0.1:8002/health (hot reload, `./src` is mounted)
- Postgres: `127.0.0.1:5433` (for DBeaver, DBUI, and Alembic from the host)

`COMPOSE_FILE` in `.env` selects the compose files (dev locally, prod on the VPS).

For host tools (Alembic, psql) the local `.env` needs:

```
DB_HOST=localhost
DB_PORT=5433
```

Inside the container, compose overrides these to `DB_HOST=db`, `DB_PORT=5432`.

## Daily commands

```bash
docker compose up -d --build     # build and start (rebuild after dependency changes)
docker compose logs -f web       # follow API logs
docker compose ps                # status
docker compose down              # stop (keeps data)

uv add <package>                 # add a dependency (commit pyproject.toml and uv.lock)
uv add --dev <package>           # dev-only dependency
uv run ruff check --fix .        # lint
uv run ruff format .             # format
```

## Migrations (Alembic)

Run on the host. Make sure the db container is up first.

```bash
# 1. change a model, then generate a migration
uv run alembic revision --autogenerate -m "what changed"

# 2. ALWAYS open the new file in alembic/versions/ and read it

# 3. apply it
uv run alembic upgrade head

# undo the last migration
uv run alembic downgrade -1
```

Notes:

- A new model file must be imported in `alembic/env.py`, otherwise autogenerate
  will not see it.
- Commit the migration file with the model change.
- Check the current state with `uv run alembic current`.

## Deploy (VPS)

The VPS runs a shared nginx-proxy (repo: `cashevide-vps-infra`). This project
lives in `/opt/deckbyte-learn-api` and joins `proxy-network`; nginx reaches it
as `deckbyte-learn-api-web:8000`. The db is on the project's private network only.

VPS `.env` must have:

```
DEBUG=false
DB_PASSWORD=<openssl rand -hex 24>
CORS_ALLOWED_ORIGINS=https://learn.deckbyte.in
COMPOSE_FILE=docker-compose.yml:docker-compose.prod.yml
```

Deploy a new version:

```bash
cd /opt/deckbyte-learn-api
git pull
docker compose up -d --build
docker compose exec web alembic upgrade head
curl https://learn-api.deckbyte.in/health
```

nginx config is `conf.d/deckbyte-learn.conf` in the infra repo. After changing it:

```bash
cd /opt/cashevide-vps-infra
docker compose exec nginx-proxy nginx -t          # test inside the container
docker compose exec nginx-proxy nginx -s reload   # only if the test passes
```

Cloudflare: `learn-api` A record (proxied), SSL mode Full (strict), Origin
certificate in the infra repo at `certs/deckbyte.pem` and `deckbyte.key`.

## Gotchas

- `POSTGRES_*` values only apply the first time the db volume is created. If you
  change `DB_PASSWORD` later you get "password authentication failed". Locally you
  can reset with `docker compose down -v` (this deletes all data).
- Never run `docker compose down -v` on the VPS once real data exists.
- Never commit `.env`. Use `.env.example` for documented defaults.
- Do not use `float` for money. `Course.price` is an integer in rupees.
- Run `ruff` before every commit. One commit, one topic.
