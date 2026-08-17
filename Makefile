.PHONY: install seed ingest run-api run-ui test evaluate docker-up docker-down

install:
	pip install -r requirements.txt

seed:
	python -m scripts.seed_database

ingest:
	python -m scripts.ingest

run-api:
	uvicorn src.api.main:app --reload --port 8000

run-ui:
	streamlit run ui/streamlit_app.py

test:
	pytest

evaluate:
	python -m scripts.evaluate

benchmark:
	python -m scripts.benchmark

docker-up:
	docker compose up -d

docker-down:
	docker compose down
