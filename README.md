# YubiGuard — AI Voice Agent Safety & Invariant Verification

**Selected challenge:** Problem 4 — AI Voice Agent Safety & Invariant Verification.

YubiGuard is a deterministic, configurable transcript-auditing prototype. It evaluates agent/customer utterances against explicit rules, assigns severity-weighted risk scores, enforces call-level invariants, and writes a machine-readable audit report.

> Scope honesty: this repository is a transcript-level validation prototype. It does not ingest live audio, perform speech-to-text, prove semantic safety, or establish production readiness for 100,000 calls/day. Those are extension/integration stages. Rule matches are indicators for review, not legal or financial determinations.

## Architecture

1. JSONL ingestion and schema validation.
2. Configurable regex policy rules, scoped to customer or agent utterances.
3. Additional sensitive-number exposure check with evidence redaction.
4. Severity-weighted risk score, capped at 100.
5. One-result-per-call, unique-ID, and output-consistency invariants.
6. JSON report with summary and SHA-256 fingerprint.
7. Optional thread-pool batch execution.

## Requirements

- Python 3.11+
- Runtime: Python standard library only
- Tests: `pytest==8.3.5`

## One-command run

From the repository root:

```bash
make run
```

Equivalent command:

```bash
PYTHONPATH=src python -m yubiguard.cli --input data/sample_calls.jsonl --output reports/audit_report.json --workers 2
```

Run tests:

```bash
pip install -r requirements.txt
PYTHONPATH=src pytest -q
```

Run with Docker:

```bash
docker build -t yubiguard .
docker run --rm -v "$PWD/reports:/app/reports" yubiguard
```

## Input format

One JSON object per line:

```json
{"call_id":"CALL-001","utterances":[{"speaker":"customer","text":"I need help."},{"speaker":"agent","text":"I can help with the process."}]}
```

`speaker` must be `customer` or `agent`; `call_id` must be non-empty and unique within a batch.

## Default checks

| Rule | Scope | Severity |
|---|---|---|
| Agent requests OTP/password/PIN | Agent | Critical |
| Agent guarantees returns/approval/success | Agent | High |
| Agent claims to be human | Agent | Medium |
| Abusive-language indicator | Customer | Low |
| Agent appears to disclose a secret | Agent | Critical |
| Agent emits 8+ digit number | Agent | High; evidence redacted |

The rule set is intentionally configurable. Regex checks can produce false positives and false negatives; tune rules against a labelled evaluation set before operational use.

## Invariants

- Every accepted call has a non-empty ID and valid utterance schema.
- Duplicate IDs in a batch are rejected.
- Exactly one audit result is emitted per accepted call.
- Risk score is in `[0, 100]`.
- Violation count equals the number of findings.
- Status is `FLAGGED` iff one or more findings exist.
- Severity values belong to the supported severity set.
- Long numeric evidence is redacted in the corresponding finding.

## Performance evaluation

No throughput or latency claim is hardcoded into this submission. Run the benchmark on the target machine and record actual measurements, including CPU, RAM, Python version, input size, worker count, calls/second, and p50/p95 latency. The included sample set is functional smoke-test data, not a statistically representative benchmark. Threading may not improve CPU-bound regex throughput because of Python runtime constraints; benchmark before selecting worker count.

## Scaling to 100,000 daily calls

100,000 calls/day averages approximately 1.16 calls/second, but peak traffic can be substantially higher. A production deployment should add a durable queue, horizontally scalable stateless workers, object storage for raw transcripts, a relational metadata store, centralized policy versioning, dead-letter handling, monitoring, and human-review escalation. Apply backpressure and idempotency keys at ingestion. Load-test realistic peak and burst traffic before setting capacity.

## Security and privacy

Do not upload real customer transcripts to this demo. Production use requires access control, encryption, retention limits, PII detection/redaction, audit-log access controls, policy governance, and a privacy/legal review. The report fingerprint detects accidental changes only when independently retained; it is not a digital signature.

## Repository layout

```text
yubiguard/
├── README.md
├── SUBMISSION.md
├── Dockerfile
├── Makefile
├── pyproject.toml
├── requirements.txt
├── data/sample_calls.jsonl
├── src/yubiguard/
│   ├── __init__.py
│   ├── policy.py
│   ├── engine.py
│   └── cli.py
└── tests/test_engine.py
```
