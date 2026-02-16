.PHONY: specs up test down

specs:
	bash download-specs.sh

up: specs
	docker compose up -d --wait

test: up
	cd .. && uv run pytest tests/ -m integration -v

down:
	docker compose down
