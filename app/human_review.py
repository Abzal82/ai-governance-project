"""Human-in-the-loop gate: some questions must be answered by a person, not by the model."""
import itertools
from dataclasses import dataclass, field
from typing import Optional

PENDING_REVIEW = "PENDING_REVIEW"
APPROVED = "APPROVED"
REJECTED = "REJECTED"
HANDLED_BY_AI = "HANDLED_BY_AI"

HANDOFF_MESSAGE = "This request requires human review."

# topic -> phrases that route a request to a person (matched case-insensitively)
SENSITIVE_TOPICS = {
    "money": ("loan", "credit", "mortgage", "compensation", "investment", "write off"),
    "law": ("lawsuit", "legal action", "attorney", "liable", "sue you", "sue the"),
    "account_closure": ("close my account", "delete my account", "close the account",
                        "block the account", "suspend", "ban this user"),
    "health": ("diagnos", "prescription", "medication", "dosage", "suicide", "self-harm"),
    "staffing": ("hire", "fire him", "fire her", "dismiss", "promote"),
    "complaint": ("speak to a human", "talk to a manager", "talk to a person"),
}


def find_topic(text: str) -> Optional[str]:
    """Return the first sensitive topic mentioned in the text, or None."""
    low = text.lower()
    for topic, phrases in SENSITIVE_TOPICS.items():
        if any(p in low for p in phrases):
            return topic
    return None


@dataclass
class Ticket:
    ticket_id: str
    text: str
    topic: str
    status: str = PENDING_REVIEW


@dataclass
class ReviewQueue:
    """Simulated review workflow (a real system would notify an employee)."""
    tickets: list = field(default_factory=list)
    _ids: itertools.count = field(default_factory=lambda: itertools.count(1), repr=False)

    def submit(self, text: str, topic: str) -> Ticket:
        ticket = Ticket(f"HR-{next(self._ids):04d}", text, topic)
        self.tickets.append(ticket)
        return ticket

    def pending(self) -> list:
        return [t for t in self.tickets if t.status == PENDING_REVIEW]

    def decide(self, ticket_id: str, approve: bool) -> Ticket:
        for t in self.tickets:
            if t.ticket_id == ticket_id:
                t.status = APPROVED if approve else REJECTED
                return t
        raise KeyError(ticket_id)
