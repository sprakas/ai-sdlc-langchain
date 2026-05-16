.PHONY: install run dev lint format clean help

# ============================================================
# Setup
# ============================================================

install: ## Install all dependencies using uv
	uv sync

install-dev: ## Install dependencies including dev extras
	uv sync --all-extras

# ============================================================
# Run
# ============================================================

run: ## Launch the Gradio UI
	uv run python main.py

ui: ## Launch the Gradio UI directly
	uv run python app/ui/app.py

# ============================================================
# Code Quality
# ============================================================

lint: ## Run ruff linter
	uv run ruff check .

format: ## Format code with ruff
	uv run ruff format .

# ============================================================
# Cleanup
# ============================================================

clean: ## Remove __pycache__ and build artifacts
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete

clean-db: ## Remove the local ChromaDB vector store
	rm -rf chroma_db/

# ============================================================
# Help
# ============================================================

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

.DEFAULT_GOAL := help
