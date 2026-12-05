"""Privacy filter: removes e-mail addresses and phone numbers from text
before it is handed to the language model."""
import re
from typing import NamedTuple

EMAIL_TOKEN = "[EMAIL]"
PHONE_TOKEN = "[PHONE]"

_EMAIL = re.compile(r"[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+")
_PHONE = re.compile(r"(?<![\w@])\+?\(?\d[\d ()\-.]{5,}\d(?!\w)")

MIN_DIGITS, MAX_DIGITS = 7, 15  # E.164 allows at most 15 digits


class Redaction(NamedTuple):
    text: str
    emails: int
    phones: int

    @property
    def found(self) -> bool:
        return bool(self.emails or self.phones)

    @property
    def kinds(self) -> list:
        return [k for k, n in (("email", self.emails), ("phone", self.phones)) if n]


def redact(text: str) -> Redaction:
    """Replace e-mails with [EMAIL] and phone numbers with [PHONE]."""
    text, emails = _EMAIL.subn(EMAIL_TOKEN, text)  # first, so digits in addresses are safe

    phones = 0

    def _swap(m: re.Match) -> str:
        nonlocal phones
        if MIN_DIGITS <= sum(ch.isdigit() for ch in m.group(0)) <= MAX_DIGITS:
            phones += 1
            return PHONE_TOKEN
        return m.group(0)

    text = _PHONE.sub(_swap, text)
    return Redaction(text, emails, phones)
