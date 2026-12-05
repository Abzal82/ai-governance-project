import pytest

from app.assistant import SupportBot
from app.audit_logger import AuditLogger
from app.privacy import redact


def test_assignment_example():
    r = redact("My name is John. Contact me at john@example.com or +123456789.")
    assert r.text == "My name is John. Contact me at [EMAIL] or [PHONE]."
    assert (r.emails, r.phones) == (1, 1)


@pytest.mark.parametrize("addr", ["a.b+tag@mail.example.org", "user_1@sub.domain.kz"])
def test_various_emails(addr):
    assert redact(f"write {addr} now").text == "write [EMAIL] now"


@pytest.mark.parametrize("phone", ["+7 701 123 45 67", "(555) 123-4567", "555.123.4567", "87011234567"])
def test_various_phones(phone):
    r = redact(f"call {phone} today")
    assert r.text == "call [PHONE] today"
    assert r.phones == 1


def test_clean_text_is_untouched():
    r = redact("Order 4821 arrived on time, thanks!")
    assert r.text == "Order 4821 arrived on time, thanks!"
    assert not r.found


def test_empty_string():
    assert redact("").text == ""


def test_counts_and_kinds():
    r = redact("x@y.com, z@w.org and 555-123-4567")
    assert (r.emails, r.phones) == (2, 1)
    assert r.kinds == ["email", "phone"]


def test_model_only_sees_redacted_text(tmp_path):
    seen = []
    bot = SupportBot(AuditLogger(str(tmp_path / "log")),
                     model=lambda p: seen.append(p) or "ok")
    bot.handle("Reach me: bob@corp.com / +123456789")
    assert seen == ["Reach me: [EMAIL] / [PHONE]"]
