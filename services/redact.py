"""Remove lab secrets from text before it is stored."""

from __future__ import annotations

import re

_BEARER = re.compile(r"Bearer\s+\S+", re.IGNORECASE)
_TOKEN = re.compile(r"lab-token-[A-Za-z0-9-]+")


def redact(text: str) -> str:
    cleaned = _BEARER.sub("Bearer [redacted]", text)
    return _TOKEN.sub("[redacted]", cleaned)
