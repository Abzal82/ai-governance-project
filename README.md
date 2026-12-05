# Support Assistant with AI Governance Controls

Lab 7 project: a customer-support assistant wrapped in three governance gates.

| Gate | Module | Tests |
|---|---|---|
| Privacy filter (e-mail, phone) | `app/privacy.py` | `tests/test_privacy.py` |
| Human review (`PENDING_REVIEW`) | `app/human_review.py` | `tests/test_human_review.py` |
| Audit trail (JSON Lines) | `app/audit_logger.py` | `tests/test_audit_logging.py` |

`app/assistant.py` chains them: log → redact → human-review check → model → log.
Documents: `governance/risk-register.csv`, `governance/ai-governance-policy.md`.
CI: `.github/workflows/governance-checks.yml` ("Governance Gate").

```bash
pip install -r requirements.txt
python -m pytest -v
python demo.py
```

Based on: <link to the forked repository>
