.DEFAULT_GOAL := help
PYTHON ?= python3

test: ## Run the tests
	$(PYTHON) -m unittest discover -s tests -v

correlate: ## Compare the two synthetic example files
	$(PYTHON) correlation_engine.py --injection sample_data/simulated_results.json --beam sample_data/radiation_results.json

help: ## Show this help
	@grep -E '^[a-z-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "%-10s %s\n",$$1,$$2}'

.PHONY: test correlate help
