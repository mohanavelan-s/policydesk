"""Mask structured personal details before storage or model calls.

Limitation: regex patterns only hide common formats (email, PAN, 12-digit ID,
Indian mobile numbers). Free-form names, street addresses, and unusual formats
pass through unchanged.
"""

import re

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]*\w")),
    ("PAN", re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")),
    ("ID_NUMBER", re.compile(r"\b\d{4}[ -]?\d{4}[ -]?\d{4}\b")),
    ("PHONE", re.compile(r"(?<!\d)(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)")),
]


def mask_pii(text: str) -> tuple[str, dict[str, int]]:
    """Replace matched PII shapes with placeholders and return counts per label."""
    found: dict[str, int] = {}
    for label, pattern in PATTERNS:
        text, count = pattern.subn(f"[{label}]", text)
        if count:
            found[label] = count
    return text, found
