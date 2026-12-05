"""Walk-through for the lab demo: redaction, human hand-off, audit trail."""
import os

from app.assistant import SupportBot, echo_model
from app.audit_logger import AuditLogger

LOG = "audit_demo.log"
if os.path.exists(LOG):
    os.remove(LOG)


def spying_model(prompt):
    print(f"   model received -> {prompt!r}")
    return echo_model(prompt)


bot = SupportBot(AuditLogger(LOG), model=spying_model)

for msg in ["How long does delivery take?",
            "My name is John. Contact me at john@example.com or +123456789.",
            "Should this customer receive a loan?"]:
    print(f"\nUSER: {msg}")
    reply = bot.handle(msg)
    if not reply.by_ai:
        print("   model received -> (not called)")
    print(f"   status: {reply.status}  ticket: {reply.ticket_id}")
    print(f"   reply : {reply.text}")

print("\nREVIEW QUEUE:", [(t.ticket_id, t.topic, t.status) for t in bot.queue.pending()])
print(f"\nAUDIT TRAIL ({LOG}):")
for e in bot.log.read():
    print("  ", e)
