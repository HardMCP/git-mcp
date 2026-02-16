.PHONY: up test down clean

up:
	cd tests/wiremock && docker compose up -d --wait

test: up
	uv run pytest tests/ -v --tb=short

down:
	cd tests/wiremock && docker compose down

clean: down
	cd tests/wiremock && docker compose rm -f
