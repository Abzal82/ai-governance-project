# Governance Policy for the Support Assistant

*Version 1.0 · owner: AI Governance Lead*

## 1. Purpose and Scope

The assistant answers everyday customer-service questions: delivery, orders, passwords, opening hours. Its job is to speed up routine support, not to take decisions that affect a customer's money, rights, health or employment. This policy covers the source code in `app/`, the tests, and anyone who operates or reviews the assistant. It is a practical lab policy; it does not claim certification against NIST AI RMF, ISO/IEC 42001 or the EU AI Act.

## 2. Data Protection

| Rule | How it is enforced |
|---|---|
| Contact details never reach the model | `app/privacy.py` swaps e-mails for `[EMAIL]` and phone numbers for `[PHONE]` before any model call |
| Minimal logging | the audit trail stores message *length*, PII *counts* and ids, never the message itself |
| No secrets in logs | passwords, API keys, tokens and `Bearer`/`sk-` strings are replaced by `[REDACTED]` |
| Secrets management | keys come from environment variables; `.env` and log files are git-ignored |

## 3. Human Oversight

A request is never answered by the model when it touches one of these topics: **money** (loans, credit, mortgages, compensation), **law** (legal action, liability), **account closure**, **health** (diagnosis, medication), **staffing** (hiring, dismissal) or an explicit **request for a person**.

In that case the user gets "This request requires human review.", a ticket (`HR-0001`, …) with status `PENDING_REVIEW` is placed in the review queue, and an employee sets it to `APPROVED` or `REJECTED`. The queue only contains already-redacted text.

## 4. Transparency

- Every model-written reply ends with a notice that it is an automated answer and should be double-checked.
- Users who are handed to a person are told so explicitly.
- This policy is available to staff and customers on request.

## 5. Audit Logging

Events are written to a JSON Lines file with a UTC timestamp and a short request id.

| Event | Meaning |
|---|---|
| `REQUEST_RECEIVED` | a message arrived |
| `PII_REDACTED` | e-mail/phone found and replaced |
| `REVIEW_ESCALATED` | the request went to the human queue |
| `RESPONSE_GENERATED` | the model produced an answer |
| `CONTROL_TRIGGERED` | a governance control (privacy filter or human review) fired |

Only the security team may read the log. Entries are retained for 90 days.

## 6. Incident Reporting

1. **Spot it** – wrong decision by the AI, personal data in a log, bypassed control, leaked key.
2. **Report it** within 24 hours to the AI Governance Lead, or open a GitHub issue labelled `governance-incident`. Include the request id, never the personal data itself.
3. **Contain it** – disable the affected feature or rotate the key.
4. **Record it** in `risk-register.csv` and add a regression test.
5. Incidents involving personal data are also passed to the Privacy Lead.
