.PHONY: backend frontend test up down
backend:
	cd backend && uvicorn app.main:app --reload --port 8000
frontend:
	cd frontend && npm install && npm run dev
test:
	cd backend && python -m pytest tests -q
up:
	docker compose up --build
down:
	docker compose down -v
