"""
Detect available accelerators on a search node.

This is the ThinkWorks equivalent of Brute Genius's xpu_probe. It does
not assume a vendor; it detects what is present and reports honestly.
"""
from __future__ import annotations

import shutil
from dataclasses import dataclass
from typing import Literal

@dataclass
class Accelerator:
    device_id: str
    name: str
    vendor: str
    memory_total_mb: int
    api: Literal["cuda", "rocm", "cann", "mxmaca", "unknown"]
    available: bool
    reason_if_unavailable: str = ""

def _detect_cuda() -> list[Accelerator]:
    try:
        import torch
    except ImportError:
        return []
    if not torch.cuda.is_available():
        return []
    out: list[Accelerator] = []
    for i in range(torch.cuda.device_count()):
        props = torch.cuda.get_device_properties(i)
        out.append(
            Accelerator(
                device_id=f"cuda:{i}",
                name=props.name,
                vendor="nvidia",
                memory_total_mb=props.total_memory // (1024 * 1024),
                api="cuda",
                available=True,
            )
        )
    return out

def _detect_rocm() -> list[Accelerator]:
    try:
        import torch
    except ImportError:
        return []
    if not (hasattr(torch, "hip") and torch.cuda.is_available()):
        return []
    out: list[Accelerator] = []
    for i in range(torch.cuda.device_count()):
        props = torch.cuda.get_device_properties(i)
        out.append(
            Accelerator(
                device_id=f"rocm:{i}",
                name=props.name,
                vendor="amd",
                memory_total_mb=props.total_memory // (1024 * 1024),
                api="rocm",
                available=True,
            )
        )
    return out

def _detect_ascend() -> list[Accelerator]:
    """Detect Huawei Ascend NPUs via the torch-npu stack, if present."""
    try:
        import torch_npu  # noqa: F401
        import torch
    except ImportError:
        return []
    if not hasattr(torch, "npu") or not torch.npu.is_available():
        return []
    out: list[Accelerator] = []
    for i in range(torch.npu.device_count()):
        out.append(
            Accelerator(
                device_id=f"npu:{i}",
                name="Ascend",
                vendor="huawei",
                memory_total_mb=0,  # filled by the runtime if available
                api="cann",
                available=True,
            )
        )
    return out

def probe_accelerators() -> list[Accelerator]:
    found = _detect_cuda() + _detect_rocm() + _detect_ascend()
    if not found:
        return []
    return found

def verify() -> int:
    """Exit 0 if at least one accelerator is available and functional."""
    accs = probe_accelerators()
    if not accs:
        print("no accelerators detected; search node cannot run")
        return 1
    try:
        import torch
        x = torch.randn(64, 64, device=accs[0].device_id)
        y = x @ x
        print(f"accelerator {accs[0].device_id} ({accs[0].name}) OK, matmul shape {tuple(y.shape)}")
    except Exception as e:  # noqa: BLE001
        print(f"accelerator {accs[0].device_id} detected but matmul failed: {e}")
        return 1
    print(f"{len(accs)} accelerator(s) available")
    return 0
