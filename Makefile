.PHONY: run test
run:
	PYTHONPATH=src python -m yubiguard.cli --input data/sample_calls.jsonl --output reports/audit_report.json --workers 2

test:
	PYTHONPATH=src pytest -q
