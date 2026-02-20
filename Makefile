# Neoclaw — run targets

.PHONY: run run-api run-ui test

# Run FastAPI ATH API (port 8000)
run-api:
	uvicorn app.main:app --reload --port 8000

# Run Flask child/parent UI (port 5000)
run-ui:
	python app.py

# Run both: API + UI (use two terminals, or run-api in background)
run: run-api

# Run tests (uses stub detector; no transformers required)
test:
	USE_STUB_DETECTOR=true pytest tests/ -v
