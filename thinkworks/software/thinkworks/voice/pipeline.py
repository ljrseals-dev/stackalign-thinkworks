"""End-to-end voice path: SIP -> ASR -> LLM -> TTS -> SIP, under the pacer."""
from __future__ import annotations

from dataclasses import dataclass

from ..pacing.tdm_pacer import Stage, TdmPacer
from .asr_client import AsrClient, AsrUpdate
from .tts_client import TtsClient
from ..runtime.engine import InferenceEngine

@dataclass
class VoiceSession:
    session_id: str
    tenant_id: str

class VoicePipeline:
    def __init__(
        self,
        pacer: TdmPacer,
        asr: AsrClient,
        engine: InferenceEngine,
        tts: TtsClient,
        system_prompt: str = "You are a helpful assistant.",
    ) -> None:
        self._pacer = pacer
        self._asr = asr
        self._engine = engine
        self._tts = tts
        self._system_prompt = system_prompt

    async def serve(self, session: VoiceSession, audio_in) -> None:
        transcript_parts: list[str] = []

        async for update in self._asr.stream(audio_in, session):
            if isinstance(update, AsrUpdate) and update.final:
                transcript_parts.append(update.text)
                break

        transcript = " ".join(transcript_parts).strip()
        if not transcript:
            return

        prefill = await self._pacer.run_slot(
            Stage.PREFILL,
            self._engine.prefill(session, self._system_prompt, transcript),
        )
        del prefill  # prefill returns the KV state; engine holds it

        tokens: list[str] = []
        first = True
        async for token in self._engine.decode_stream(session):
            stage = Stage.DECODE if first else Stage.DECODE
            first = False
            tokens.append(token)
            if len(tokens) == 1:
                # first token triggers TTS; subsequent tokens stream into it
                await self._pacer.run_slot(
                    Stage.TTS,
                    self._tts.begin(session, token),
                )
            else:
                await self._tts.feed(session, token)

        await self._pacer.run_slot(Stage.EGRESS, self._tts.finish(session))
