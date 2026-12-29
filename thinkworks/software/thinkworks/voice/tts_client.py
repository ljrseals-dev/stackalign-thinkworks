"""TTS client. Streams audio out under the pacer."""
from __future__ import annotations

from typing import Any


class TtsClient:
    async def begin(self, session: Any, first_token: str) -> None:
        return None

    async def feed(self, session: Any, token: str) -> None:
        return None

    async def finish(self, session: Any) -> None:
        return None
