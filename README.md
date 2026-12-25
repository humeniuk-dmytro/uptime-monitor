# URL Uptime Monitor

[![CI](https://github.com/humeniuk-dmytro/uptime-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/humeniuk-dmytro/uptime-monitor/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

A small backend service that checks HTTP endpoints on a schedule, stores every result, detects when a
service goes down or recovers, and sends a webhook on each change.

**Stack:** Python 3.12, FastAPI, async SQLAlchemy, MariaDB, httpx. The scheduler is a plain `asyncio`
worker, with no external queue.

## Quick start

```bash
docker compose up --build
```

API: `http://localhost:8001`, Swagger UI: `http://localhost:8001/docs`.

<details>
<summary>Without Docker</summary>

```bash
cp .env.example .env          # point DATABASE_URL at your MariaDB
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

</details>

## API

| Method | URL | What it does |
|---|---|---|
| POST | `/monitors` | Create a monitor |
| GET | `/monitors` | List monitors |
| GET | `/monitors/{id}` | Monitor details |
| PATCH | `/monitors/{id}` | Update a monitor |
| DELETE | `/monitors/{id}` | Soft delete |
| GET | `/monitors/{id}/history` | Check history |
| GET | `/monitors/{id}/uptime?window=24h` | Uptime %, window `1h`, `24h`, `7d` or `30d` |
| GET | `/healthz` | Health check |

```bash
curl -X POST http://localhost:8001/monitors \
  -H "Content-Type: application/json" \
  -d '{"name": "Example", "url": "https://example.com", "check_interval_sec": 60,
       "expected_status": 200, "timeout_sec": 10}'
```

## How a state changes

```mermaid
stateDiagram-v2
    [*] --> unknown
    unknown --> up: first success
    unknown --> down: 3 failures in a row
    up --> down: 3 failures in a row
    down --> up: first success
```

Three failures in a row are required before `down`, so one lost packet does not raise an alert. Every change is
written to `transitions`; if the monitor has a `webhook_url`, a POST request is sent as well.

## Database

| Table | Contents | Index and why it exists |
|---|---|---|
| `monitors` | What to check | `status + last_checked_at`: the worker looks up due monitors on every tick |
| `checks` | Every check result | `monitor_id + checked_at DESC`: used by both `/history` and `/uptime` |
| `transitions` | State change log | `monitor_id`: changes of one monitor |

## Tests

```bash
pytest -q
```

Unit tests cover the state machine and the uptime calculation and need no database. CI also starts the
whole stack with Docker Compose, creates a monitor through the API and waits until the worker marks it `up`.

## Known limits

- No authentication: run it on a private network only.
- `/history` has a simple `limit`, without cursor pagination.
- `expected_status` is a single code, not a range such as `2xx`.
- Due monitors are checked one after another, so many slow endpoints delay each other.

## License

MIT
