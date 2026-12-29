"""Weight ROM manifest: the machine's identity, signed and attestable."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

@dataclass
class Quantization:
    bits: int
    scheme: str  # "int4", "fp4", "fp8", "ternary", ...

@dataclass
class QualityDelta:
    """Measured quality delta vs. the FP16 reference, per benchmark."""
    benchmark: str
    reference_score: float
    quantized_score: float

    @property
    def delta(self) -> float:
        return self.quantized_score - self.reference_score

@dataclass
class RomManifest:
    model_id: str
    base_model_hash: str
    quantization: Quantization
    rom_part_number: str
    source_checkpoint_hash: str
    build_timestamp: str
    build_host: str
    build_recipe_version: str
    quality_deltas: list[QualityDelta] = field(default_factory=list)
    signature: str | None = None

    def canonical_bytes(self) -> bytes:
        d = asdict(self)
        d.pop("signature", None)
        return json.dumps(d, sort_keys=True, separators=(",", ":")).encode()

    def digest(self) -> str:
        return hashlib.sha256(self.canonical_bytes()).hexdigest()

    def write(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(asdict(self), indent=2, sort_keys=True))

    @classmethod
    def read(cls, path: str | Path) -> "RomManifest":
        data: dict[str, Any] = json.loads(Path(path).read_text())
        data["quantization"] = Quantization(**data["quantization"])
        data["quality_deltas"] = [QualityDelta(**d) for d in data["quality_deltas"]]
        return cls(**data)

def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()
