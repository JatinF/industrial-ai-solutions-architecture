"""Optional hosted model adapter. This module does not send a request."""

from __future__ import annotations

import os

MODEL = "grok-4.7"
BASE_URL = "https://api.x.ai/v1"


class HostedModelNotConfigured(RuntimeError):
    pass


class HostedModelBlocked(RuntimeError):
    pass


def complete(prompt: str) -> str:
    """Refuse both an empty key and a present key. The prompt is not transmitted."""

    del prompt
    if os.environ.get("XAI_API_KEY", "").strip():
        raise HostedModelBlocked("XAI_API_KEY is set. This reference run does not send it.")
    raise HostedModelNotConfigured("XAI_API_KEY is unset. No model call is made.")
