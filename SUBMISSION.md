# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Vaishnavi Botcha  
**Institution & Roll Identifier:** VIT-AP University | 23BCE7582  
**GitHub Repository Link:** [ADD PUBLIC REPOSITORY URL]  
**Target Commit Hash:** [ADD FROZEN 7–40 CHARACTER COMMIT SHA]

## 1. Problem Definition
The challenge asks for a framework to continuously audit autonomous voice agents at a stated scale of 100,000 daily calls for policy violations and safety breaches. YubiGuard implements a transcript-level prototype that checks agent/customer utterances against configurable policy rules, produces severity-labelled findings, and preserves machine-readable audit output.

## 2. Solution Approach with Use Case
A call transcript is supplied as JSONL. The system validates its schema, checks each utterance, calculates a severity-weighted risk score, and generates a per-call result plus batch summary. A reviewer can inspect flagged calls and evidence. Deterministic rules were selected for reproducibility and low runtime overhead; the trade-off is that regex rules cannot reliably understand context, sarcasm, or paraphrases.

## 3. User Interface Design
The current prototype exposes a command-line interface and JSON report rather than a graphical dashboard. This keeps the evaluation path small, reproducible, and automatable. A dashboard can be added as a separate consumer of the report schema.

## 4. System Architecture & Technical Approach
The implementation uses Python 3.11+ and the standard library. JSONL is the ingestion format; lists and dictionaries represent calls and findings; compiled regular expressions implement configurable indicators. Each finding contains a rule ID, severity, utterance index, and bounded evidence. Risk is the sum of configured severity weights, capped at 100. Batch execution optionally uses `ThreadPoolExecutor`. SHA-256 over canonical JSON provides a report fingerprint for change detection, not a cryptographic signature.

## 5. Invariants, Concurrency & Edge Conditions
The engine rejects missing call IDs, malformed utterances, invalid speakers, and duplicate IDs in a batch. It asserts risk bounds, finding-count consistency, valid severity values, and status consistency. Tests cover safe calls, OTP requests, guaranteed outcomes, abusive-language indicators, invalid inputs, duplicate IDs, sequential/parallel parity, summary counts, and redaction of long numeric evidence. Thread-pool mapping preserves input order.

## 6. Empirical Benchmarks & Performance Metrics
The repository includes functional sample data and automated tests, but no performance figures are claimed without execution on a specified machine. Before final evaluation, record hardware, operating system, Python version, worker count, call count, transcript-size distribution, elapsed time, calls/second, and p50/p95 per-call latency. The sample data is not a representative benchmark.

## 7. Trade-Off Analysis & Scalability Limits
A dependency-light, deterministic engine improves reproducibility and auditability but sacrifices semantic coverage. Regex rules may create false positives/negatives and require labelled-data calibration. At 10× scale, likely bottlenecks include ingestion, transcript storage, regex evaluation, and centralized report writes. A production architecture should use durable queues, stateless horizontal workers, partitioned storage, idempotent processing, policy versioning, observability, and human-review escalation. Peak/burst load testing is required; average daily volume alone is insufficient for capacity planning.

## 8. AI Assistance Audit Log
AI assistance: OpenAI ChatGPT was used to help structure the implementation, documentation, and test plan. The generated code was reviewed and tested locally before submission. **Observed AI-generated defects and corrections:** Initial regex literals were over-escaped, so a smoke test failed to detect an OTP request. The literals were corrected and the test was rerun. A separate unit test exposed that the guarantee rule matched “guaranteed returns” but not “returns are guaranteed”; the pattern was broadened and the regression test now passes. The final local suite passes 10 tests. No claim is made that AI-generated output is inherently correct.
