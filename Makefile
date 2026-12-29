.PHONY: setup dev backend frontend migrate seed test build compose-up compose-down

setup:
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

compose-up:
	docker compose -f deploy/compose.yaml up -d --build

compose-down:
	docker compose -f deploy/compose.yaml down

migrate:
	cd backend && alembic upgrade head

seed:
	cd backend && python -m app.seed

backend:
	cd backend && uvicorn app.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

test:
	cd backend && python -m pytest -q
	cd frontend && npm run typecheck

build:
	cd frontend && npm run build
