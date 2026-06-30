.PHONY: help up down build logs migrate seed test fmt

help:
	@echo "up       - поднять все сервисы (docker compose up --build)"
	@echo "down     - остановить и удалить контейнеры"
	@echo "logs     - логи всех сервисов"
	@echo "migrate  - применить миграции внутри контейнера api"
	@echo "seed     - загрузить seed-данные внутри контейнера api"
	@echo "test     - запустить pytest локально"

up:
	docker compose up --build

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f

migrate:
	docker compose exec api alembic upgrade head

seed:
	docker compose exec api python -m app.seed

test:
	pytest
