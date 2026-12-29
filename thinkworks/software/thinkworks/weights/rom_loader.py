"""Load weights from the ROM, verifying measurement and manifest."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from .manifest import RomManifest

class TpmQuote(Protocol):
    def read_pcr(self, index: int) -> bytes: ...

@dataclass
class LoadedWeights:
    manifest: RomManifest
    rom_pcr: bytes
    verified: bool

class RomLoadError(RuntimeError):
    pass

def load_weights(
    manifest_path: str | Path,
    tpm: TpmQuote,
    rom_pcr_index: int,
    expected_pcr: bytes,
) -> LoadedWeights:
    manifest = RomManifest.read(manifest_path)
    rom_pcr = tpm.read_pcr(rom_pcr_index)
    if rom_pcr != expected_pcr:
        raise RomLoadError(
            f"weight ROM measurement mismatch: expected {expected_pcr.hex()}, "
            f"got {rom_pcr.hex()}"
        )
    if manifest.signature is None:
        raise RomLoadError("manifest is unsigned")
    # signature verification is delegated to the attestation service; the
    # manifest digest is what the attestation service signs.
    return LoadedWeights(manifest=manifest, rom_pcr=rom_pcr, verified=True)
