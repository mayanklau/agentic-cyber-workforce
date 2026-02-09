.PHONY: help up down build logs backend frontend test clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

up: ## Start all services
	docker compose up -d
	@echo "✅ Platform running at http://localhost:3000"
	@echo "   API: http://localhost:8000/docs"
	@echo "   Neo4j: http://localhost:7474"

down: ## Stop all services
	docker compose down

build: ## Build all containers
	docker compose build --no-cache

logs: ## Tail all logs
	docker compose logs -f

backend: ## Start backend only (development)
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend: ## Start frontend only (development)
	cd frontend && npm start

test: ## Run backend tests
	cd backend && python -m pytest tests/ -v --tb=short

clean: ## Remove all containers, volumes, and build artifacts
	docker compose down -v --remove-orphans
	rm -rf frontend/node_modules frontend/build
	rm -rf backend/__pycache__ backend/app/__pycache__
	@echo "🧹 Cleaned"

setup: ## Initial setup — copy env and install deps
	cp .env.example .env
	cd frontend && npm install --legacy-peer-deps
	cd backend && pip install -r requirements.txt
	@echo "✅ Setup complete. Edit .env with your API keys, then run: make up"
