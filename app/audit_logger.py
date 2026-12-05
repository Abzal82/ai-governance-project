"""Append-only audit trail written as JSON Lines."""
import json
import os
import re
from datetime import datetime, timezone

REQUEST_RECEIVED = "REQUEST_RECEIVED"
PII_REDACTED = "PII_REDACTED"
REVIEW_ESCALATED = "REVIEW_ESCALATED"
RESPONSE_GENERATED = "RESPONSE_GENERATED"
CONTROL_TRIGGERED = "CONTROL_TRIGGERED"

KNOWN_EVENTS = frozenset({REQUEST_RECEIVED, PII_REDACTED, REVIEW_ESCALATED,
                          RESPONSE_GENERATED, CONTROL_TRIGGERED})

_SECRET_FIELDS = ("password", "passwd", "api_key", "apikey", "token", "secret", "authorization")
_SECRET_VALUES = re.compile(r"sk-[\w\-]{8,}|Bearer\s+\S+|ghp_\w{20,}|AKIA[0-9A-Z]{16}")


def _clean(value):
    if isinstance(value, dict):
        return {k: "[REDACTED]" if any(s in k.lower() for s in _SECRET_FIELDS) else _clean(v)
                for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    if isinstance(value, str):
        return _SECRET_VALUES.sub("[REDACTED]", value)
    return value


class AuditLogger:
    def __init__(self, path: str | None = None):
        self.path = path or os.environ.get("AUDIT_LOG_PATH", "audit.jsonl")

    def record(self, event: str, **fields) -> dict:
        if event not in KNOWN_EVENTS:
            raise ValueError(f"unknown audit event: {event}")
        entry = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                 "event": event, **_clean(fields)}
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry

    def read(self) -> list:
        if not os.path.exists(self.path):
            return []
        with open(self.path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def events(self) -> list:
        return [e["event"] for e in self.read()]
