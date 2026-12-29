"""Silicon catalog — public numbers as of mid-2020s. None means unpublished."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Part:
    vendor: str
    name: str
    memory_gb: Optional[float]
    bandwidth_tb_s: Optional[float]
    fp16_tflops: Optional[float]
    fp8_tflops: Optional[float]
    tdp_w: Optional[float]
    interconnect_gb_s: Optional[float]
    software_stack: Optional[str]
    source_citation: str
    date_recorded: date


CATALOG: list[Part] = [
    Part("Huawei", "Ascend 910C", 128, 3.2, 800, None, None, 784, "CANN", "vendor public", date(2025, 6, 1)),
    Part("Cambricon", "MLU 590", 96, None, 345, None, None, None, None, "vendor public", date(2025, 6, 1)),
    Part("Cambricon", "MLU 690", 196, None, 700, None, None, 890, None, "vendor public", date(2026, 1, 1)),
    Part("Enflame", "L600", 144, 3.6, None, None, None, None, None, "vendor public", date(2025, 12, 1)),
    Part("MetaX", "C600", 144, None, None, None, None, None, None, "vendor public", date(2026, 1, 1)),
    Part("Iluvatar", "Tianyao 300", 144, None, None, None, None, None, None, "press claim 1.05x H200", date(2026, 1, 1)),
    Part("Innosilicon", "Fenghua 3", 112, 2.24, 78, None, 450, None, None, "vendor public", date(2025, 6, 1)),
    Part("T-Head", "M890", 144, None, None, None, None, 800, None, "vendor public", date(2025, 12, 1)),
    Part("Moore Threads", "S4000", 48, None, 98, None, 450, None, None, "vendor public", date(2025, 6, 1)),
    Part("Moore Threads", "S5000", 80, 1.6, None, 1000, None, 784, None, "vendor public", date(2026, 1, 1)),
    Part("NVIDIA", "H100 SXM", 80, 3.35, None, None, 700, None, "CUDA", "public datasheet", date(2023, 1, 1)),
    Part("NVIDIA", "H200", 141, 4.8, None, None, 700, None, "CUDA", "public datasheet", date(2024, 6, 1)),
]


def stale(part: Part, max_age_days: int = 180, today: date | None = None) -> bool:
    today = today or date.today()
    return (today - part.date_recorded).days > max_age_days
