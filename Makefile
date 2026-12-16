.PHONY: format check

format:
	cd frontend && npm run format
	cd backend && uv run ruff check --fix . && uv run ruff format .

check:
	cd frontend && npm run format:check
	cd backend && uv run ruff check . && uv run ruff format --check .
