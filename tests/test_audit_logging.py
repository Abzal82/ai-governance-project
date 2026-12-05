import json

import pytest

from app import audit_logger as al
from app.assistant import SupportBot


@pytest.fixture
def bot(tmp_path):
    return SupportBot(al.AuditLogger(str(tmp_path / "audit.jsonl")))


def test_plain_request_trail(bot):
    bot.handle("Where is my parcel?")
    assert bot.log.events() == ["REQUEST_RECEIVED", "RESPONSE_GENERATED"]


def test_pii_trail(bot):
    bot.handle("my mail is a@b.io")
    ev = bot.log.events()
    assert "PII_REDACTED" in ev and "CONTROL_TRIGGERED" in ev and "RESPONSE_GENERATED" in ev


def test_review_trail(bot):
    bot.handle("Should this customer receive a loan?")
    ev = bot.log.events()
    assert "REVIEW_ESCALATED" in ev and "CONTROL_TRIGGERED" in ev
    assert "RESPONSE_GENERATED" not in ev


def test_entries_have_timestamp_and_request_id(bot):
    bot.handle("hello")
    for e in bot.log.read():
        assert e["ts"].endswith("+00:00") and e["request_id"]


def test_unknown_event_rejected(bot):
    with pytest.raises(ValueError):
        bot.log.record("MADE_UP")


def test_secrets_are_removed(bot):
    bot.log.record(al.CONTROL_TRIGGERED, password="hunter2", api_key="abc",
                   note="use Bearer xyz.123 or sk-live12345678")
    raw = open(bot.log.path, encoding="utf-8").read()
    for secret in ("hunter2", "xyz.123", "sk-live12345678"):
        assert secret not in raw


def test_no_raw_pii_or_message_text_in_log(bot):
    bot.handle("Contact me at john@example.com or +123456789")
    raw = open(bot.log.path, encoding="utf-8").read()
    assert "john@example.com" not in raw and "123456789" not in raw
    assert "Contact me" not in raw
    assert all(json.loads(line) for line in raw.splitlines())
