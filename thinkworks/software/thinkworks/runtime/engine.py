"""vLLM-class serving wrapper. Loads from weight ROM, serves decode steps."""
from __future__ import annotations

from typing import Any, AsyncIterator


class InferenceEngine:
    async def prefill(self, session: Any, system_prompt: str, transcript: str) -> Any:
        return {"kv": None}

    async def decode_stream(self, session: Any) -> AsyncIterator[str]:
        for tok in ["Hello", ",", " ", "how", " ", "can", " ", "I", " ", "help", "?"]:
            yield tok
