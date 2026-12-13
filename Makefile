.DEFAULT_GOAL := help
.PHONY: help dev down reset-db migrate generate install test test-api test-web lint lint-api lint-web fmt ci

API := cd api &&
WEB := cd web &&

# Events per second and extra flags for `make generate`.
RATE ?= 20
ARGS ?=

help: ## List targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  make %-10s %s\n", $$1, $$2}'

dev: ## Build and run db, api and web with reload
	docker compose up --build

down: ## Stop the stack (keeps data)
	docker compose down

reset-db: ## Stop the stack and DELETE the database volume
	docker compose down --volumes

migrate: ## Apply migrations and seeds against the compose db
	docker compose up -d --wait db
	docker compose run --rm --build api python -m app.migrate

generate: web/node_modules/.package-lock.json ## Stream fake events as JSON lines (RATE=, ARGS=)
	@$(API) uv run --quiet python -m app.devtools.fake_feed --rate $(RATE) $(ARGS)

install: web/node_modules/.package-lock.json ## Install local dependencies
	$(API) uv sync

web/node_modules/.package-lock.json: web/package.json web/package-lock.json
	$(WEB) npm ci

test: test-api test-web ## Run all tests

test-api:
	$(API) uv run pytest

test-web: web/node_modules/.package-lock.json
	$(WEB) npm run test

lint: lint-api lint-web ## Lint, format check and type check

lint-api:
	$(API) uv run ruff check .
	$(API) uv run ruff format --check .

lint-web: web/node_modules/.package-lock.json
	$(WEB) npm run lint
	$(WEB) npm run typecheck

fmt: web/node_modules/.package-lock.json ## Auto-fix lint and formatting
	$(API) uv run ruff check --fix .
	$(API) uv run ruff format .
	$(WEB) npm run lint -- --fix

ci: lint test ## What CI runs
