FROM python:3.12-slim

WORKDIR /app
COPY behavior_benchmarks/ ./behavior_benchmarks/
COPY evidence/ ./evidence/
COPY results/ ./results/
COPY exploratory/ ./exploratory/
COPY data/ ./data/
COPY scripts/ ./scripts/
COPY catalog.json datasets.json splits.json benchmark_protocol.json pyproject.toml README.md ./

ENV PYTHONUNBUFFERED=1 \
    BB_MCP_HOSTED=1 \
    PORT=8080

EXPOSE 8080
CMD ["python3", "-m", "behavior_benchmarks.cli", "mcp", "serve", "--http", "--host", "0.0.0.0", "--port", "8080"]
