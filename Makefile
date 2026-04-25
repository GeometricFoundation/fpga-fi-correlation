.DEFAULT_GOAL := help
RESULTS := ./correlation_results
correlate: ## Run correlation with sample data
    python3 correlation_engine.py --simulated sample_data/simulated_results.json --radiation sample_data/radiation_results.json --output $(RESULTS)
test: ## Run tests
    python3 -m pytest tests/ -v
dashboard: ## Start dashboard on :8081
    python3 dashboard_server.py --port 8081 --output-dir $(RESULTS)
install: ## Install deps
    pip install -r requirements.txt
clean: ## Remove results
    rm -rf $(RESULTS)/*.json $(RESULTS)/*.html
help: ## Show help
    @grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | sort | awk 'BEGIN{FS=":.*?## "}{printf "\033[36m%-18s\033[0m %s\n",$$1,$$2}'
