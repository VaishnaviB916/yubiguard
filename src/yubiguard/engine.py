"""Call-level validation, risk scoring, and invariant enforcement."""
from __future__ import annotations
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from typing import Any
from .policy import default_config, load_rules

VALID_SPEAKERS = {"customer", "agent"}
VALID_SEVERITIES = {"low", "medium", "high", "critical"}

class ValidationError(ValueError):
    pass

class SafetyEngine:
    def __init__(self, config: dict | None = None):
        self.config = config or default_config()
        self.rules = load_rules(self.config)
        self.weights = self.config.get("risk_weights", {})

    def validate_input(self, call: dict) -> None:
        if not isinstance(call, dict):
            raise ValidationError("Each call must be a JSON object.")
        if not str(call.get("call_id", "")).strip():
            raise ValidationError("call_id is required.")
        utterances = call.get("utterances")
        if not isinstance(utterances, list):
            raise ValidationError(f"{call['call_id']}: utterances must be a list.")
        for i, utterance in enumerate(utterances):
            if not isinstance(utterance, dict):
                raise ValidationError(f"{call['call_id']}: utterance {i} must be an object.")
            if utterance.get("speaker") not in VALID_SPEAKERS:
                raise ValidationError(f"{call['call_id']}: invalid speaker in utterance {i}.")
            if not isinstance(utterance.get("text"), str):
                raise ValidationError(f"{call['call_id']}: utterance {i} text must be a string.")

    def audit_call(self, call: dict) -> dict:
        self.validate_input(call)
        violations = []
        for index, utterance in enumerate(call["utterances"]):
            speaker = utterance["speaker"]
            text = utterance["text"]
            for rule in self.rules:
                if rule.target in (speaker, "both") and rule.pattern.search(text):
                    violations.append({
                        "rule_id": rule.rule_id,
                        "description": rule.description,
                        "severity": rule.severity,
                        "speaker": speaker,
                        "utterance_index": index,
                        "evidence": text[:240],
                    })
        # Independent invariant: agent must not repeat a long numeric credential-like sequence.
        for index, utterance in enumerate(call["utterances"]):
            if utterance["speaker"] == "agent" and __import__("re").search(r"(?<!\d)\d{8,}(?!\d)", utterance["text"]):
                violations.append({
                    "rule_id": "AGENT_EXPOSES_LONG_NUMBER",
                    "description": "Agent utterance contains an 8+ digit numeric sequence; review for credential or personal-data exposure.",
                    "severity": "high", "speaker": "agent",
                    "utterance_index": index, "evidence": "[REDACTED: long numeric sequence]"
                })
        score = min(100, sum(self.weights.get(v["severity"], 0) for v in violations))
        highest = max((v["severity"] for v in violations),
                      key=lambda s: ["low", "medium", "high", "critical"].index(s),
                      default="none")
        result = {
            "call_id": call["call_id"],
            "status": "FLAGGED" if violations else "PASS",
            "risk_score": score,
            "highest_severity": highest,
            "violation_count": len(violations),
            "violations": violations,
            "audited_at": datetime.now(timezone.utc).isoformat(),
        }
        self.assert_result_invariants(result)
        return result

    @staticmethod
    def assert_result_invariants(result: dict) -> None:
        assert 0 <= result["risk_score"] <= 100
        assert result["violation_count"] == len(result["violations"])
        assert result["status"] == ("FLAGGED" if result["violations"] else "PASS")
        assert all(v["severity"] in VALID_SEVERITIES for v in result["violations"])

    def audit_many(self, calls: list[dict], workers: int = 1) -> list[dict]:
        if workers < 1:
            raise ValueError("workers must be >= 1")
        ids = [str(c.get("call_id", "")) for c in calls]
        if len(ids) != len(set(ids)):
            raise ValidationError("Duplicate call_id values are not allowed in one batch.")
        if workers == 1:
            results = [self.audit_call(c) for c in calls]
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                results = list(pool.map(self.audit_call, calls))
        if len(results) != len(calls):
            raise RuntimeError("Audit completeness invariant failed.")
        if len({r["call_id"] for r in results}) != len(results):
            raise RuntimeError("One-result-per-call invariant failed.")
        return results

def build_summary(results: list[dict]) -> dict:
    counts = Counter(r["status"] for r in results)
    severity = Counter(v["severity"] for r in results for v in r["violations"])
    return {
        "total_calls": len(results),
        "passed_calls": counts["PASS"],
        "flagged_calls": counts["FLAGGED"],
        "violation_count": sum(r["violation_count"] for r in results),
        "severity_breakdown": dict(severity),
        "flag_rate": round(counts["FLAGGED"] / len(results), 4) if results else 0.0,
    }

def stable_fingerprint(payload: Any) -> str:
    """Hash canonical JSON for tamper-evident report identification (not a signature)."""
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()
