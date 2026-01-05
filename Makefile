.PHONY: help createmigrations migrate downgrade test docker-build docker-up docker-down docker-reset docker-logs docker-shell docker-migrate docker-test clean

help:
	@echo "Available commands:"
	@echo ""
	@echo "  Database:"
	@echo "    make createmigrations <message>  # Autogenerate a new migration"
	@echo "    make migrate                     # Apply all migrations"
	@echo "    make downgrade REV=<revision>    # Revert migration"
	@echo ""
	@echo "  Docker:"
	@echo "    make docker-build                # Build Docker images"
	@echo "    make docker-up                   # Start containers (detached)"
	@echo "    make docker-down                 # Stop and remove containers"
	@echo "    make docker-reset                # Stop containers and remove volumes"
	@echo "    make docker-logs                 # View container logs"
	@echo "    make docker-shell                # Open shell in API container"
	@echo "    make docker-migrate              # Run migrations in container"
	@echo "    make docker-test                 # Run tests in container"
	@echo ""
	@echo "  Other:"
	@echo "    make test                        # Run tests locally"
	@echo "    make clean                       # Remove generated files"


createmigrations:
	@if [ "$*" = "" ]; then \
		echo "Error: You must provide a migration message"; \
		echo "Usage: make createmigrations \"Add users table\""; \
		exit 1; \
	fi
	alembic revision --autogenerate -m "$*"


migrate:
	alembic upgrade head


downgrade:
ifndef REV
	$(error REV is required. Usage: make downgrade REV=<revision>)
endif
	alembic downgrade $(REV)

test:
	PYTHONPATH=. pytest -v


# Docker commands
requirements.txt:
	poetry export -f requirements.txt --output requirements.txt --without-hashes

docker-build: requirements.txt
	docker-compose build

docker-up: requirements.txt
	docker-compose up -d --build

docker-down:
	docker-compose down

docker-reset:
	docker-compose down -v

docker-logs:
	docker-compose logs -f

docker-shell:
	docker-compose exec api /bin/bash

docker-migrate:
	docker-compose exec api alembic upgrade head

docker-test:
	docker-compose exec api pytest -v

clean:
	rm -f requirements.txt
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true