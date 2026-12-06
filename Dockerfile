FROM python:3.11.11-slim
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
COPY data ./data
RUN pip install --no-cache-dir .
CMD ["python", "-m", "yubiguard.cli", "--input", "data/sample_calls.jsonl", "--output", "reports/audit_report.json", "--workers", "2"]
