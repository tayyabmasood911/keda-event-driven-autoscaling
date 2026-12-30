.PHONY: help lint test validate clean

help:
	@echo "Available commands:"
	@echo "  make lint      - Lint YAML manifests and check worker.py syntax"
	@echo "  make test      - Run pytest validation suite"
	@echo "  make validate  - Run lint and test checks"
	@echo "  make clean     - Remove Python cache artifacts"

lint:
	yamllint -d "{extends: relaxed, rules: {line-length: disable}}" *.yaml .github/workflows/ci.yml
	python3 -m py_compile worker.py

test:
	pytest tests/test_validation.py -v

validate: lint test

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
