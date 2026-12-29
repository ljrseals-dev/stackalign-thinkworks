"""ASR card client (TW-ASR-A). Streaming transcript + end-of-speech."""
from __future__ import annotations

from dataclasses import dataclass
from typing import AsyncIterator, Any


@dataclass
class AsrUpdate:
    text: str
    final: bool
    confidence: float = 1.0


class AsrClient:
    """gRPC client stub for TW-ASR-A. Replace with real card RPC in production."""

    async def stream(self, audio_in: Any, session: Any) -> AsyncIterator[AsrUpdate]:
        # Synthetic end-of-speech for local tests
        yield AsrUpdate(text="hello from the caller", final=True)
