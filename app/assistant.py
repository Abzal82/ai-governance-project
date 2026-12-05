"""Customer-support assistant with governance gates in front of the language model.

Order of processing for every message:
  1. audit  REQUEST_RECEIVED   (length only - the raw text is never logged)
  2. privacy.redact()          -> audit PII_REDACTED + CONTROL_TRIGGERED
  3. human_review.find_topic() -> audit REVIEW_ESCALATED + CONTROL_TRIGGERED, model NOT called
  4. model(clean_text)         -> audit RESPONSE_GENERATED

`echo_model` is a stand-in. In the forked application replace it with the real LLM call;
it must only ever be given the redacted text.
"""
import uuid
from dataclasses import dataclass

from app import human_review as hr
from app.audit_logger import (CONTROL_TRIGGERED, PII_REDACTED, REQUEST_RECEIVED,
                              RESPONSE_GENERATED, REVIEW_ESCALATED, AuditLogger)
from app.privacy import redact

AI_NOTICE = "-- Automated answer from our AI assistant; please double-check anything important."


def echo_model(prompt: str) -> str:
    return f'Thanks for writing to support. Regarding "{prompt}" - we are looking into it.'


@dataclass
class Reply:
    request_id: str
    status: str
    text: str
    by_ai: bool
    ticket_id: str | None = None


class SupportBot:
    def __init__(self, logger: AuditLogger | None = None,
                 queue: hr.ReviewQueue | None = None, model=echo_model):
        self.log = logger or AuditLogger()
        self.queue = queue or hr.ReviewQueue()
        self.model = model

    def handle(self, message: str) -> Reply:
        rid = uuid.uuid4().hex[:8]
        self.log.record(REQUEST_RECEIVED, request_id=rid, chars=len(message))

        clean = redact(message)
        if clean.found:
            self.log.record(PII_REDACTED, request_id=rid, kinds=clean.kinds,
                            emails=clean.emails, phones=clean.phones)
            self.log.record(CONTROL_TRIGGERED, request_id=rid, control="privacy_filter")

        topic = hr.find_topic(clean.text)
        if topic:
            ticket = self.queue.submit(clean.text, topic)
            self.log.record(REVIEW_ESCALATED, request_id=rid, ticket=ticket.ticket_id, topic=topic)
            self.log.record(CONTROL_TRIGGERED, request_id=rid, control="human_review", topic=topic)
            return Reply(rid, hr.PENDING_REVIEW, hr.HANDOFF_MESSAGE, False, ticket.ticket_id)

        answer = self.model(clean.text)
        self.log.record(RESPONSE_GENERATED, request_id=rid, chars=len(answer))
        return Reply(rid, hr.HANDLED_BY_AI, f"{answer}\n{AI_NOTICE}", True)


if __name__ == "__main__":
    bot = SupportBot()
    print("Support bot (type 'exit' to quit)")
    while (line := input("> ")).strip().lower() != "exit":
        r = bot.handle(line)
        print(f"[{r.status}] {r.text}")
