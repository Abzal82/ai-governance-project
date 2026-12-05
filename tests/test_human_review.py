import pytest

from app import human_review as hr
from app.assistant import SupportBot
from app.audit_logger import AuditLogger


@pytest.mark.parametrize("text,topic", [
    ("Should this customer receive a loan?", "money"),
    ("Can you raise my credit line?", "money"),
    ("I will take legal action against you", "law"),
    ("Please close my account today", "account_closure"),
    ("What medication should I take?", "health"),
    ("Should we hire this candidate?", "staffing"),
    ("I want to talk to a manager", "complaint"),
])
def test_topic_detection(text, topic):
    assert hr.find_topic(text) == topic


@pytest.mark.parametrize("text", ["Where is my parcel?", "How do I change my password?"])
def test_ordinary_questions_pass(text):
    assert hr.find_topic(text) is None


def test_bot_hands_off_and_skips_model(tmp_path):
    calls = []
    bot = SupportBot(AuditLogger(str(tmp_path / "log")), model=lambda p: calls.append(p) or "x")
    reply = bot.handle("Should this customer receive a loan?")
    assert reply.status == hr.PENDING_REVIEW
    assert reply.text == "This request requires human review."
    assert reply.by_ai is False and calls == []


def test_ticket_lifecycle(tmp_path):
    bot = SupportBot(AuditLogger(str(tmp_path / "log")))
    reply = bot.handle("Approve a mortgage for me, my mail is a@b.io")
    assert bot.queue.pending()[0].ticket_id == reply.ticket_id
    assert "a@b.io" not in bot.queue.pending()[0].text  # queue holds redacted text only
    assert bot.queue.decide(reply.ticket_id, approve=False).status == hr.REJECTED
    assert bot.queue.pending() == []


def test_unknown_ticket():
    with pytest.raises(KeyError):
        hr.ReviewQueue().decide("HR-9999", True)
