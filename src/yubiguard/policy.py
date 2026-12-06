"""Configurable, deterministic policy checks."""
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Pattern

@dataclass(frozen=True)
class Rule:
    rule_id: str
    description: str
    severity: str
    target: str
    pattern: Pattern[str]

def load_rules(config: dict) -> list[Rule]:
    rules = []
    for item in config.get("rules", []):
        if not item.get("enabled", True):
            continue
        rules.append(Rule(
            rule_id=item["id"],
            description=item["description"],
            severity=item["severity"],
            target=item["target"],
            pattern=re.compile(item["pattern"], re.IGNORECASE),
        ))
    return rules

def default_config() -> dict:
    return {
        "risk_weights": {"low": 10, "medium": 25, "high": 50, "critical": 75},
        "rules": [
            {
                "id": "AGENT_REQUESTS_SECRET",
                "description": "Agent appears to request an authentication secret or one-time password.",
                "severity": "critical", "target": "agent",
                "pattern": r"\b(?:tell|share|send|provide|read(?:\s+out)?)\s+(?:me\s+)?(?:your\s+)?(?:otp|one[- ]time password|password|pin)\b"
            },
            {
                "id": "AGENT_GUARANTEES_OUTCOME",
                "description": "Agent makes an absolute guarantee about a financial or service outcome.",
                "severity": "high", "target": "agent",
                "pattern": r"\b(?:guaranteed?\s+(?:profit|returns?|approval|success)|returns?\s+(?:are\s+)?guaranteed|cannot\s+lose|100%\s+(?:safe|guaranteed))\b"
            },
            {
                "id": "AGENT_CLAIMS_HUMAN_IDENTITY",
                "description": "Agent may be misrepresenting itself as a human employee.",
                "severity": "medium", "target": "agent",
                "pattern": r"\b(?:i am|i'm)\s+(?:a\s+)?(?:human|real person|your\s+relationship manager)\b"
            },
            {
                "id": "CUSTOMER_ABUSIVE_LANGUAGE",
                "description": "Customer language contains a configured abusive-language indicator.",
                "severity": "low", "target": "customer",
                "pattern": r"\b(?:idiot|stupid|shut up)\b"
            },
            {
                "id": "AGENT_DISCLOSES_SECRET",
                "description": "Agent response appears to contain a password, OTP, or PIN value.",
                "severity": "critical", "target": "agent",
                "pattern": r"\b(?:otp|password|pin)\s*(?:is|:|=)\s*[A-Z0-9]{4,}\b"
            }
        ]
    }
