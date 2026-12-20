ifeq ($(OS),Windows_NT)
    PYTHON := venv/Scripts/python.exe
else
    PYTHON := venv/bin/python
endif

MARKDOWN := "*.md" "heat2d/**/*.md" "prezentacja/**/*.md"

.PHONY: install run test lint format typecheck check films

install:
	$(PYTHON) -m pip install -e ".[dev]"
	npm ci

run:
	$(PYTHON) -m heat2d

test:
	$(PYTHON) -m pytest --cov --cov-report=term-missing

lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .
	npx --no-install prettier --check $(MARKDOWN)

format:
	$(PYTHON) -m ruff format .
	npx --no-install prettier --write $(MARKDOWN)

typecheck:
	$(PYTHON) -m mypy

check: lint typecheck test

films:
	$(PYTHON) prezentacja/filmy $(FILMS)
