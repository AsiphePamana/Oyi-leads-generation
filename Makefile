.PHONY: help build up down restart logs test clean migrate seed backup restore

# Default target
help:
	@echo "Oyi Lead Generator - Available Commands:"
	@echo ""
	@echo "Development:"
	@echo "  make build          - Build Docker images"
	@echo "  make up             - Start all services"
	@echo "  make down           - Stop all services"
	@echo "  make restart        - Restart all services"
	@echo "  make logs           - View logs (all services)"
	@echo "  make logs-backend   - View backend logs"
	@echo "  make logs-celery    - View Celery worker logs"
	@echo ""
	@echo "Database:"
	@echo "  make migrate        - Run database migrations"
	@echo "  make migrate-create - Create new migration"
	@echo "  make seed           - Seed database with test data"
	@echo "  make db-shell       - Open PostgreSQL shell"
	@echo "  make backup         - Backup database"
	@echo "  make restore        - Restore database from backup"
	@echo ""
	@echo "Testing:"
	@echo "  make test           - Run all tests"
	@echo "  make test-backend   - Run backend tests"
	@echo "  make test-frontend  - Run frontend tests"
	@echo "  make coverage       - Generate coverage report"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint           - Run linters"
	@echo "  make format         - Format code"
	@echo "  make security       - Run security checks"
	@echo ""
	@echo "Utilities:"
	@echo "  make shell          - Open backend shell"
	@echo "  make clean          - Clean up containers and volumes"
	@echo "  make ps             - Show running containers"
	@echo "  make flower         - Open Celery Flower dashboard"

# Build Docker images
build:
	docker-compose build

# Start all services
up:
	docker-compose up -d
	@echo "Services started! Access:"
	@echo "  Frontend: http://localhost"
	@echo "  Backend API: http://localhost:8000"
	@echo "  API Docs: http://localhost:8000/docs"
	@echo "  Flower: http://localhost:5555"

# Stop all services
down:
	docker-compose down

# Restart all services
restart:
	docker-compose restart

# View logs
logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

logs-celery:
	docker-compose logs -f celery-worker

logs-frontend:
	docker-compose logs -f frontend

# Database migrations
migrate:
	docker-compose exec backend alembic upgrade head

migrate-create:
	@read -p "Enter migration message: " msg; \
	docker-compose exec backend alembic revision --autogenerate -m "$$msg"

migrate-rollback:
	docker-compose exec backend alembic downgrade -1

# Seed database
seed:
	docker-compose exec backend python scripts/seed_database.py

# Database shell
db-shell:
	docker-compose exec postgres psql -U postgres -d oyi_leads

# Backup database
backup:
	@mkdir -p backups
	docker-compose exec -T postgres pg_dump -U postgres oyi_leads > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "Database backed up to backups/"

# Restore database
restore:
	@read -p "Enter backup file name: " file; \
	docker-compose exec -T postgres psql -U postgres oyi_leads < backups/$$file

# Run tests
test:
	docker-compose exec backend pytest tests/ -v

test-backend:
	docker-compose exec backend pytest tests/ -v --cov=app

test-frontend:
	cd frontend && npm test

coverage:
	docker-compose exec backend pytest tests/ -v --cov=app --cov-report=html
	@echo "Coverage report generated in htmlcov/"

# Code quality
lint:
	docker-compose exec backend flake8 app
	docker-compose exec backend black --check app
	cd frontend && npm run lint

format:
	docker-compose exec backend black app
	cd frontend && npm run format

security:
	docker-compose exec backend bandit -r app
	cd frontend && npm audit

# Shell access
shell:
	docker-compose exec backend python

backend-shell:
	docker-compose exec backend bash

frontend-shell:
	docker-compose exec frontend sh

# Celery Flower
flower:
	@echo "Opening Flower dashboard..."
	@open http://localhost:5555 || xdg-open http://localhost:5555

# Show running containers
ps:
	docker-compose ps

# Clean up
clean:
	docker-compose down -v
	docker system prune -f
	rm -rf __pycache__ .pytest_cache htmlcov .coverage
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Production deployment
deploy-prod:
	@echo "Deploying to production..."
	git push origin main
	@echo "CI/CD pipeline will handle deployment"

# Install dependencies
install:
	pip install -r requirements.txt
	cd frontend && npm install

# Create .env file
env:
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo ".env file created. Please update with your values."; \
	else \
		echo ".env file already exists"; \
	fi

# Initialize project
init: env build up migrate seed
	@echo "Project initialized successfully!"
	@echo "Access the application at http://localhost"

# Health check
health:
	@echo "Checking service health..."
	@curl -f http://localhost:8000/health || echo "Backend: DOWN"
	@curl -f http://localhost/health || echo "Frontend: DOWN"
	@docker-compose exec redis redis-cli ping || echo "Redis: DOWN"
	@docker-compose exec postgres pg_isready -U postgres || echo "PostgreSQL: DOWN"
