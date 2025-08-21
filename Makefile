.PHONY: help install dev test lint format clean run migrate db-up db-down

help:
	@echo "Available commands:"
	@echo "  install     Install dependencies"
	@echo "  dev         Install dev dependencies"
	@echo "  test        Run tests"
	@echo "  lint        Run linting"
	@echo "  format      Format code"
	@echo "  clean       Clean up"
	@echo "  run         Run the application"
	@echo "  run-pg      Run with PostgreSQL"
	@echo "  migrate     Run database migrations"
	@echo "  db-up       Start PostgreSQL database"
	@echo "  db-down     Stop PostgreSQL database"

install:
	poetry install --only=main

dev:
	poetry install
	poetry run pre-commit install

test:
	ENV_FILE=.env.test poetry run pytest

test-cov:
	ENV_FILE=.env.test poetry run pytest --cov=app --cov-report=html

test-pg:
	ENV_FILE=.env.postgresql poetry run pytest

lint:
	poetry run flake8 app tests
	poetry run mypy app

format:
	poetry run black app tests
	poetry run isort app tests

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .coverage htmlcov/ .pytest_cache/ .mypy_cache/

# Run with SQLite (default)
run:
	poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run with PostgreSQL
run-pg:
	cp .env.postgresql .env
	poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

migrate:
	poetry run alembic upgrade head

migrate-create:
	@read -p "Migration name: " name; \
	poetry run alembic revision --autogenerate -m "$name"

# Database commands
db-up:
	docker-compose up -d db

db-down:
	docker-compose down

db-reset:
	docker-compose down -v
	docker-compose up -d db

# Environment switching
use-sqlite:
	cp .env.example .env
	@echo "Switched to SQLite"

use-postgresql:
	cp .env.postgresql .env
	@echo "Switched to PostgreSQL - make sure to run 'make db-up' first"

use-test:
	cp .env.test .env
	@echo "Switched to test environment"

# Full environment
docker-build:
	docker build -t library-management .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f app