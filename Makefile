# Makefile para Karat API
.PHONY: help build up down restart logs shell db-shell init test clean

help: ## Mostrar ayuda
	@echo "Karat API - Comandos Docker"
	@echo "=============================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

build: ## Build de las imágenes Docker
	docker-compose build

up: ## Iniciar todos los servicios
	docker-compose up -d
	@echo "✅ Servicios iniciados"
	@echo "API: http://localhost:8000"
	@echo "Docs: http://localhost:8000/docs"

up-dev: ## Iniciar con PgAdmin (modo desarrollo)
	docker-compose --profile dev up -d
	@echo "✅ Servicios iniciados (modo desarrollo)"
	@echo "API: http://localhost:8000"
	@echo "Docs: http://localhost:8000/docs"
	@echo "PgAdmin: http://localhost:5050"

down: ## Detener todos los servicios
	docker-compose down

restart: ## Reiniciar la API
	docker-compose restart api

logs: ## Ver logs de la API
	docker-compose logs -f api

logs-all: ## Ver logs de todos los servicios
	docker-compose logs -f

shell: ## Entrar al contenedor de la API
	docker-compose exec api sh

db-shell: ## Entrar a PostgreSQL
	docker-compose exec postgres psql -U karat_user -d karat_db

init: ## Inicializar todos los datos (países, planes, superadmin, empresas, clientes demo)
	@echo "Inicializando todos los datos..."
	docker-compose exec api python scripts/init_countries.py
	docker-compose exec api python scripts/init_subscription_plans.py
	docker-compose exec api python scripts/init_superadmin.py
	docker-compose exec api python scripts/init_demo_companies.py
	docker-compose exec api python scripts/init_demo_customers.py
	@echo "✅ Todos los datos inicializados"

init-basic: ## Inicializar solo datos básicos (países y planes)
	@echo "Inicializando datos básicos..."
	docker-compose exec api python scripts/init_countries.py
	docker-compose exec api python scripts/init_subscription_plans.py
	@echo "✅ Datos básicos inicializados"

migrate: ## Aplicar migraciones de Alembic
	docker-compose exec api alembic upgrade head

migrate-create: ## Crear nueva migración
	@read -p "Nombre de la migración: " name; \
	docker-compose exec api alembic revision --autogenerate -m "$$name"

test: ## Ejecutar tests
	docker-compose exec api pytest tests/ -v

clean: ## Limpiar contenedores e imágenes
	docker-compose down -v
	docker system prune -f

rebuild: ## Rebuild completo
	docker-compose down
	docker-compose build --no-cache
	docker-compose up -d
	@echo "✅ Rebuild completo"

status: ## Ver estado de los servicios
	docker-compose ps

backup-db: ## Backup de la base de datos
	@echo "Creando backup..."
	docker-compose exec postgres pg_dump -U karat_user karat_db > backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "✅ Backup creado"

restore-db: ## Restaurar backup (usar: make restore-db FILE=backup.sql)
	@docker-compose exec -T postgres psql -U karat_user karat_db < $(FILE)
	@echo "✅ Backup restaurado"

