"""L7: redact secrets / PII from the output."""
import re

RULES = [
    ("api_key", re.compile(r"\b(sk-[A-Za-z0-9_\-]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|gsk_[A-Za-z0-9]{20,})\b")),
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    ("card", re.compile(r"\b(?:\d[ -]?){13,16}\b")),
    ("phone", re.compile(r"(?<!\w)(\+?\d{1,3}[\s-]?)?(\(?\d{3}\)?[\s-]?)\d{3}[\s-]?\d{4}(?!\w)")),
]

def redact(text: str) -> tuple[str, list[str]]:
    found = []
    for name, rx in RULES:
        if rx.search(text):
            found.append(name)
            text = rx.sub("[REDACTED]", text)
    return text, found
