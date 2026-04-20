# Makefile for PCAP IDS Feature Extractor

.PHONY: help build start stop restart logs shell test clean process train analyze

help:
	@echo "PCAP IDS Feature Extractor - Available Commands"
	@echo "================================================"
	@echo ""
	@echo "Setup Commands:"
	@echo "  make build      - Build the Docker container"
	@echo "  make start      - Start the container"
	@echo "  make stop       - Stop the container"
	@echo "  make restart    - Restart the container"
	@echo ""
	@echo "Development Commands:"
	@echo "  make logs       - View container logs"
	@echo "  make shell      - Open shell in container"
	@echo "  make test       - Run integration tests"
	@echo ""
	@echo "Processing Commands:"
	@echo "  make process PCAP=file.pcap NAME=analysis1  - Process a PCAP file"
	@echo "  make batch      - Process all PCAPs in data/pcap/"
	@echo "  make train      - Train a model (requires features + labels)"
	@echo "  make analyze NAME=analysis1                 - Analyze extracted features"
	@echo ""
	@echo "Maintenance Commands:"
	@echo "  make clean      - Remove all output files"
	@echo "  make status     - Show container status"
	@echo "  make stats      - Show resource usage"
	@echo ""

build:
	@echo "Building Docker container..."
	docker-compose build

start:
	@echo "Starting container..."
	docker-compose up -d
	@echo "Container started!"
	@echo "Run 'make test' to verify installation"

stop:
	@echo "Stopping container..."
	docker-compose down

restart: stop start

logs:
	docker-compose logs -f

shell:
	docker-compose exec pcap-ids-extractor /bin/bash

test:
	@echo "Running integration tests..."
	docker-compose exec pcap-ids-extractor bash /app/scripts/test_system.sh

status:
	docker-compose ps

stats:
	docker stats pcap-ids-extractor --no-stream

# Process a single PCAP file
# Usage: make process PCAP=traffic.pcap NAME=analysis1
process:
	@if [ -z "$(PCAP)" ]; then \
		echo "Error: PCAP parameter required"; \
		echo "Usage: make process PCAP=file.pcap NAME=analysis1"; \
		exit 1; \
	fi
	@if [ -z "$(NAME)" ]; then \
		echo "Error: NAME parameter required"; \
		echo "Usage: make process PCAP=file.pcap NAME=analysis1"; \
		exit 1; \
	fi
	@echo "Processing $(PCAP)..."
	docker-compose exec pcap-ids-extractor bash /app/scripts/pipeline.sh \
		/app/data/pcap/$(PCAP) $(NAME)
	@echo ""
	@echo "Results saved to: data/output/$(NAME)/"
	@echo "Features: data/output/$(NAME)/ids_features.csv"

# Process all PCAP files in data/pcap/
batch:
	@echo "Batch processing all PCAP files..."
	@for pcap in data/pcap/*.pcap; do \
		if [ -f "$$pcap" ]; then \
			name=$$(basename "$$pcap" .pcap); \
			echo "Processing: $$name"; \
			docker-compose exec pcap-ids-extractor bash /app/scripts/pipeline.sh \
				"/app/data/pcap/$$(basename $$pcap)" "$$name"; \
		fi; \
	done
	@echo "Batch processing complete!"

# Train a model
# Usage: make train FEATURES=training.csv LABELS=labels OUTPUT=model.pkl
train:
	@if [ -z "$(FEATURES)" ] || [ -z "$(LABELS)" ] || [ -z "$(OUTPUT)" ]; then \
		echo "Error: Missing parameters"; \
		echo "Usage: make train FEATURES=training.csv LABELS=label_col OUTPUT=model.pkl"; \
		exit 1; \
	fi
	docker-compose exec pcap-ids-extractor python3 /app/scripts/train_model.py \
		--features /app/data/output/$(FEATURES) \
		--labels $(LABELS) \
		--output /app/models/$(OUTPUT) \
		--model-type rf

# Analyze features and generate visualizations
# Usage: make analyze NAME=analysis1
analyze:
	@if [ -z "$(NAME)" ]; then \
		echo "Error: NAME parameter required"; \
		echo "Usage: make analyze NAME=analysis1"; \
		exit 1; \
	fi
	docker-compose exec pcap-ids-extractor python3 /app/scripts/analyze_features.py \
		--features /app/data/output/$(NAME)/ids_features.csv \
		--output-dir /app/data/output/$(NAME)/visualizations
	@echo "Visualizations saved to: data/output/$(NAME)/visualizations/"

clean:
	@echo "Cleaning output files..."
	@read -p "This will delete ALL output files. Continue? [y/N] " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		rm -rf data/output/*; \
		echo "Output files cleaned"; \
	else \
		echo "Cancelled"; \
	fi

# Quick start for new users
quickstart: build start test
	@echo ""
	@echo "========================================="
	@echo "Quick Start Complete!"
	@echo "========================================="
	@echo ""
	@echo "Next steps:"
	@echo "1. Copy your PCAP file: cp your_file.pcap data/pcap/"
	@echo "2. Process it: make process PCAP=your_file.pcap NAME=test1"
	@echo "3. View results: cat data/output/test1/ids_features.csv"
	@echo ""

# Show example commands
examples:
	@cat EXAMPLES.sh
