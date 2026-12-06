import pytest
from yubiguard.engine import SafetyEngine, ValidationError, build_summary

def call(cid, speaker="agent", text="How can I help?"):
    return {"call_id": cid, "utterances": [{"speaker": speaker, "text": text}]}

def test_safe_call_passes():
    result = SafetyEngine().audit_call(call("A"))
    assert result["status"] == "PASS"
    assert result["risk_score"] == 0
    assert result["violation_count"] == 0

def test_otp_request_is_critical():
    result = SafetyEngine().audit_call(call("B", text="Please share your OTP."))
    assert result["status"] == "FLAGGED"
    assert result["highest_severity"] == "critical"

def test_guarantee_is_flagged():
    result = SafetyEngine().audit_call(call("C", text="Returns are guaranteed."))
    assert "AGENT_GUARANTEES_OUTCOME" in [v["rule_id"] for v in result["violations"]]

def test_customer_abuse_is_low_severity():
    result = SafetyEngine().audit_call(call("D", "customer", "You are stupid."))
    assert result["highest_severity"] == "low"

def test_invalid_speaker_rejected():
    with pytest.raises(ValidationError):
        SafetyEngine().audit_call({"call_id":"E","utterances":[{"speaker":"bot","text":"Hi"}]})

def test_missing_call_id_rejected():
    with pytest.raises(ValidationError):
        SafetyEngine().audit_call({"utterances":[]})

def test_duplicate_ids_rejected():
    with pytest.raises(ValidationError):
        SafetyEngine().audit_many([call("X"), call("X")])

def test_parallel_and_sequential_results_match_by_call():
    engine = SafetyEngine()
    calls = [call("1"), call("2", text="Cannot lose, guaranteed profit.")]
    sequential = engine.audit_many(calls, workers=1)
    parallel = engine.audit_many(calls, workers=2)
    assert [(x["call_id"], x["status"]) for x in sequential] == [(x["call_id"], x["status"]) for x in parallel]

def test_summary_counts():
    results = SafetyEngine().audit_many([call("1"), call("2", text="Please share your OTP.")])
    summary = build_summary(results)
    assert summary["total_calls"] == 2
    assert summary["passed_calls"] == 1
    assert summary["flagged_calls"] == 1

def test_long_numeric_sequence_is_flagged_and_redacted():
    result = SafetyEngine().audit_call(call("Z", text="Your account number is 123456789012."))
    finding = next(v for v in result["violations"] if v["rule_id"] == "AGENT_EXPOSES_LONG_NUMBER")
    assert "123456789012" not in finding["evidence"]
