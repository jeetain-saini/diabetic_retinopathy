.PHONY: help install dev test up down logs fmt

help:
	@echo "install  - install backend deps into ./.venv"
	@echo "dev      - run the API locally (reload)"
	@echo "test     - run backend tests"
	@echo "up/down  - docker compose up/down"

install:
	./.venv/Scripts/python.exe -m pip install -r backend/requirements.txt

dev:
	cd backend && ../.venv/Scripts/uvicorn.exe app.main:app --reload --port 8000

test:
	cd backend && ../.venv/Scripts/python.exe -m pytest -q

up:
	docker compose up --build -d

down:
	docker compose down

logs:
	docker compose logs -f api
