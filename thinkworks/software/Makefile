.PHONY: bootstrap lint test perf run clean search-test

bootstrap:
	python -m pip install -e ".[dev,search]"

lint:
	ruff check thinkworks search silicon tests
	ruff format --check thinkworks search silicon tests
	mypy thinkworks search silicon || true

test:
	pytest tests/unit -q --tb=short

perf:
	python -m tests.perf.slo_gate || true
	python -m tests.perf.voice_bench || true

run:
	uvicorn thinkworks.api:app --host 0.0.0.0 --port 8080 --reload

search-test:
	pytest tests/ -q -k search || true

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .mypy_cache .ruff_cache dist build *.egg-info
