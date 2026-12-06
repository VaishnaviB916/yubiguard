"""Command-line entry point."""
import argparse
import json
from pathlib import Path
from .engine import SafetyEngine, build_summary, stable_fingerprint

def read_jsonl(path: Path) -> list[dict]:
    calls = []
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if line.strip():
                try:
                    calls.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON on line {line_no}: {exc}") from exc
    return calls

def main():
    parser = argparse.ArgumentParser(description="Audit voice-agent call transcripts.")
    parser.add_argument("--input", default="data/sample_calls.jsonl")
    parser.add_argument("--output", default="reports/audit_report.json")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()

    calls = read_jsonl(Path(args.input))
    engine = SafetyEngine()
    results = engine.audit_many(calls, workers=args.workers)
    report = {
        "product": "YubiGuard",
        "report_version": "1.0",
        "summary": build_summary(results),
        "calls": results,
    }
    report["fingerprint_sha256"] = stable_fingerprint(report)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["summary"], indent=2))
    print(f"Report written to: {output}")
    print(f"Fingerprint: {report['fingerprint_sha256']}")

if __name__ == "__main__":
    main()
