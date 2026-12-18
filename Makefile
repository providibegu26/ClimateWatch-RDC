PYTHON ?= .venv/bin/python
PIP ?= .venv/bin/pip
STREAMLIT ?= .venv/bin/streamlit
DBT ?= .venv/bin/dbt
export PYTHONPATH := $(CURDIR)

.PHONY: setup ingest transform dbt-run dbt-test dashboard test pipeline up down clean

setup:
	python3 -m venv .venv
	$(PIP) install -r requirements.txt
	test -f .env || cp .env.example .env

ingest:
	$(PYTHON) -m ingestion.pipeline

transform:
	$(PYTHON) -m ingestion.transform

pipeline: ingest transform

dbt-run:
	cd dbt && ../$(DBT) run --profiles-dir .

dbt-test:
	cd dbt && ../$(DBT) test --profiles-dir .

dashboard:
	$(STREAMLIT) run dashboard/app.py

test:
	$(PYTHON) -m pytest -q

# Docker / Airflow : nécessite Docker, absent de certaines machines de développement.
up:
	docker compose up -d

down:
	docker compose down

clean:
	rm -rf data/lake data/warehouse data/raw data/quality dbt/target dbt/logs .pytest_cache
