# AssistFlow — Developer Makefile

SHELL := /usr/bin/env bash
.DEFAULT_GOAL := help

PYTHON ?= .venv/bin/python
PYTEST ?= .venv/bin/pytest

.PHONY: help sync test-fast test-assistflow test-utils test lint bench clean

help: ## Show available AssistFlow targets
	@echo "AssistFlow Targets:"
	@LC_ALL=C grep -E '^[a-zA-Z0-9_-]+:[^#]*## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":[^#]*## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

sync: ## Install/sync runtime dependencies with uv
	uv sync

test-assistflow: ## Run AssistFlow runtime & bridge unit tests
	$(PYTEST) tests/assistflow -q

test-utils: ## Run offline utility unit tests
	$(PYTEST) tests/utils/test_ansi_strip.py tests/utils/test_atomic_replace_symlinks.py tests/utils/test_fast_safe_load.py tests/utils/test_roundtrip_yaml_comment_properties.py tests/utils/test_spill_safety.py tests/utils/test_unicode_tag_strip.py -q

test-fast: test-assistflow test-utils ## Run fast offline verification suite

test: ## Run full offline pytest suite (excludes integration & live markers)
	$(PYTEST) tests

lint: ## Run Ruff lint checks
	ruff check src tests/assistflow

bench: ## Run live local agent startup/prewarm/TTFT benchmark
	$(PYTHON) scripts/bench_live_agent.py

clean: ## Remove local pytest and bytecode caches
	rm -rf .pytest_cache .ruff_cache
	find src tests -type d -name "__pycache__" -prune -exec rm -rf {} +
