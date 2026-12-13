# trading-blotter

Internal real-time trading blotter. FastAPI + PostgreSQL 16 on the back, React + TypeScript on the front.

**Status: skeleton.** It builds, runs, connects and tests. No orders flow through it yet.

## Quick start

Needs Docker, [uv](https://docs.astral.sh/uv/) and Node 22.13+ (or 24+).

```sh
make dev        # db + api + web, with reload
```

| What      | Where                                                |
| --------- | ---------------------------------------------------- |
| UI        | http://localhost:5173                                |
| API       | http://localhost:8000 (`/healthz`, `/readyz`, `/docs`) |
| WebSocket | `ws://localhost:8000/ws/blotter` (UI goes via the Vite proxy) |
| Postgres  | `localhost:5433`, user / password / db `blotter`     |

Ports are bound to 127.0.0.1 only; there is no authentication yet. To change ports, copy `.env.example` to `.env`.

## Commands

| Command         | Does                                                        |
| --------------- | ----------------------------------------------------------- |
| `make dev`      | Build and run the stack                                     |
| `make test`     | pytest and Vitest (no database needed)                      |
| `make lint`     | ruff check + format check, ESLint, `tsc`                    |
| `make ci`       | `lint` then `test`                                          |
| `make fmt`      | Auto-fix                                                    |
| `make migrate`  | Apply migrations and seeds to the compose database          |
| `make generate` | Stream fake events to stdout, e.g. `RATE=200 ARGS="--seed 1 --duplicate-rate 0.05"` |
| `make down`     | Stop the stack, keep data                                   |
| `make reset-db` | Stop the stack and **delete** the database volume           |

## Layout

```
api/app/
  main.py  config.py  db.py  migrate.py
  schemas.py        wire contracts: inbound events, outbound WebSocket messages
  ws.py             WebSocket endpoint (stub: sends hello)
  routers/          health; the rest are empty
  domain/           pure logic: order_state, positions
  services/         ingestion, fanout
  devtools/         fake_feed
web/src/
  types.ts          mirrors the outbound messages in schemas.py
  components/       Layout, Blotter, VirtualizedTable
  hooks/            useBlotterSocket
  grid/  lib/       visible range, filter/sort, keyboard, rAF batcher
db/
  migrations/       plain SQL, applied in filename order
  seeds/            idempotent dev reference data
```

## Intended data flow

```
venue / fake_feed --> ingestion --(one tx)--> Postgres
                          |
                          +--(after commit)--> FanoutHub --> WebSocket --> rAF batcher --> grid
```

`make generate` currently only prints JSON lines. Connecting it to ingestion is part of the TODO work.

## Conventions

- **Money and quantity** are `NUMERIC(20,8)` in the database, `Decimal` in Python and strings in JSON. Never float.
- **Migrations** are immutable once applied: the runner stores a checksum and refuses edited files. Add a new file.
- **Contracts:** change `api/app/schemas.py` and `web/src/types.ts` together.
- **Reload:** `api/app` and `web/src` are mounted into the containers. Dependency or config changes need `make dev` again (it rebuilds).
