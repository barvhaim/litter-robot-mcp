.PHONY: help install dev run inspector test-connection format lint test clean

help:
	@echo "Available commands:"
	@echo "  make install         - Install dependencies"
	@echo "  make dev             - Install dev dependencies"
	@echo "  make run             - Run the MCP server"
	@echo "  make inspector       - Run MCP Inspector for debugging"
	@echo "  make test-connection - Test connection to Litter-Robot API"
	@echo "  make format          - Format code with black"
	@echo "  make lint            - Lint code with pylint"
	@echo "  make test            - Run tests (not yet implemented)"
	@echo "  make clean           - Remove virtual environment and cache files"

install:
	uv sync

dev:
	uv sync --group dev

run:
	uv run python main.py

inspector:
	npx @modelcontextprotocol/inspector uv run python main.py

test-connection:
	uv run python test_connection.py

format:
	uv run black .

lint:
	uv run pylint main.py

test:
	@echo "No tests configured yet"
	@echo "Consider adding: pytest with pytest-asyncio"

clean:
	rm -rf .venv
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
