# Text-to-SQL (llama.cpp)

FastAPI service that turns **natural language** into **read-only PostgreSQL** (`SELECT` / `WITH`) using the **llama.cpp** HTTP server (OpenAI-compatible `POST /v1/chat/completions`). The live schema is read from PostgreSQL’s catalog and injected into the prompt.

## Stack

- **API**: Python 3.12, FastAPI, SQLAlchemy, `uv`
- **LLM**: `ghcr.io/ggml-org/llama.cpp:server` + a **GGUF** model on disk
- **Database**: PostgreSQL 16 (sample schema in `docker/postgres/init.sql`)

## Prerequisites

- Docker and Docker Compose
- A **GGUF** file under `models/` (name must match `LLAMA_MODEL_FILE` in `.env`)

## Environment files

- **`.env.example`** — committed template with **default ports** and safe defaults. Copy it to create your local file.
- **`.env`** — your local overrides (passwords, flags, paths). It is **gitignored** so secrets and machine-specific values are not pushed to Git.

Docker Compose reads **`.env`** for `env_file` on the `api` service, so create it once: `cp .env.example .env`.

## Quick start

1. Create `.env` from the template (edit if needed):

   ```bash
   cp .env.example .env
   ```

2. Place your model file, e.g. `models/model.gguf` (or set `LLAMA_MODEL_FILE` accordingly).

3. Start all services:

   ```bash
   docker compose up --build -d
   ```

4. Check containers:

   ```bash
   docker compose ps
   ```

   `tts-llama` must be **running**. If it exits immediately, see [Troubleshooting](#troubleshooting).

5. Smoke test:

   ```bash
   curl -s http://localhost:8000/api/health
   curl -s http://localhost:8080/health
   ```

Default ports (standard dev defaults; override in `.env` if needed):

| Service       | Host URL |
|---------------|----------|
| API + Swagger | `http://localhost:8000` (`/docs`) — uvicorn default |
| llama-server  | `http://localhost:8080` — common in llama.cpp HTTP examples |
| PostgreSQL    | `localhost:5432` |

## API

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/text-to-sql` | Body: `{"question": "..."}` → `sql` + `schema_preview` |
| `POST` | `/api/execute-sql` | Runs validated `SELECT`/`WITH` when `ALLOW_SQL_EXECUTE=true` |
| `GET`  | `/api/health` | Liveness |

**`schema_preview`**: pseudo-DDL built from `information_schema` and sent to the model (response may be truncated for size).

**`execute-sql`**: wraps your query as `SELECT * FROM (<your sql>) AS _q LIMIT 100`.

### Example

```bash
curl -s -X POST http://localhost:8000/api/text-to-sql \
  -H "Content-Type: application/json" \
  -d '{"question":"How many rows are in products?"}'
```

## Configuration

See `.env.example`. Important variables:

| Variable | Role |
|----------|------|
| `DATABASE_URL` | SQLAlchemy URL (`postgresql+psycopg://...`) — Compose overrides this for the `api` service |
| `LLAMA_BASE_URL` | Base URL of llama-server (no trailing path); app calls `.../v1/chat/completions` |
| `LLAMA_MODEL_NAME` | Model name sent in the JSON body (llama-server often ignores or echoes it) |
| `ALLOW_SQL_EXECUTE` | `true` to enable `POST /api/execute-sql` (off by default) |
| `LLAMA_MODEL_FILE` | Filename under `/models` inside the llama container |

After changing `.env`, restart affected services, e.g. `docker compose up -d api`.

## Local development (without Docker for the API)

```bash
uv sync
source .venv/bin/activate
# export variables from .env or use a tool of your choice
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You still need PostgreSQL and llama-server reachable at the URLs in your `.env`.

When you change dependencies: `uv lock` and commit `uv.lock`.

## Project layout

```
app/
  api/           # Routes and Pydantic models
  db/            # Engine + catalog → DDL text for prompts
  services/      # LLM client, generation, SQL guard, query runner
  config.py
  deps.py
  main.py
docker/postgres/init.sql
models/          # GGUF files (gitignored except .gitkeep)
pyproject.toml
uv.lock
.python-version
```

## Security notes

- Generated SQL is heuristically restricted to **one** `SELECT` or `WITH` statement.
- Keep **`ALLOW_SQL_EXECUTE=false`** unless you trust callers and the model output.
- For production, add authentication, rate limits, and stricter SQL parsing if needed.

## Troubleshooting

**`connection refused` on port 8080** (llama-server)  
Usually `tts-llama` is not running. Check:

```bash
docker compose ps -a
docker compose logs llama-server --tail 80
```

Typical cause: missing or misnamed GGUF (`/models/<LLAMA_MODEL_FILE>`).

**502 on `/api/text-to-sql`**  
LLM not ready, wrong `LLAMA_BASE_URL`, or timeout — increase `LLAMA_HTTP_TIMEOUT_S` and inspect API + llama logs.

**Download a small test model (example)**

```bash
mkdir -p models
curl -L -o models/model.gguf \
  "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf"
```

## License

Specify as needed for your use case.
