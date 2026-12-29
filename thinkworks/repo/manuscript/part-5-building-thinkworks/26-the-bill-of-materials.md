# Chapter 26

## The Bill of Materials

The bill of materials is where the design meets the purchasing department. It is not glamorous. It is the document that turns a design into a quote, a quote into a purchase order, and a purchase order into a machine.

The reference SKU is a 4U chassis with two host CPUs, four LLM cards, two ASR cards, one ROM card, two DPU cards, eight NVMe drives, four PSUs, and a backplane. The exact part numbers will depend on the supplier situation at the time of purchase — the BOM is a template, not a fixed list. The template has the following structure.

Subsystem by subsystem:

Chassis. 4U, 19-inch, 800 mm deep, 14 slots, passive backplane, front-to-back airflow, 600 CFM. Vendor: a standard chassis manufacturer (Supermicro, Chenbro, or a Chinese equivalent). Qty: 1.

Backplane. PCIe 6.0 / CXL 3.0 switch fabric, 14 slots, traffic-class pacing configuration in firmware, measured at boot. Vendor: a custom board from a contract manufacturer, with a Broadcom / Microchip / Marvell switch ASIC. Qty: 1.

Host card. 2× x86-64 or ARM Neoverse CPUs, ≥ 64 cores each, BMC (AST2600 or later), TPM 2.0, SPI secure-boot ROM, DDR5-6400 (512 GB–1* TB), Redfish and IPMI. Vendor: a standard host board vendor (Supermicro, ASRock Rack, or a Chinese equivalent). Qty: 1 (the host card carries both CPUs and the BMC).

LLM cards. Four of the cards from Part Four, PCIe 6.0 ×16 or CXL 3.0, ≥ 80 GB HBM3e each (or the 144 GB class from the Chinese fleet). Vendor: Huawei, Cambricon, Enflame, MetaX, Iluvatar, NVIDIA (if export *allows). Qty: 4 (reference configuration; can be 6 or 8 in the higher *configurations).

ASR cards. Two of the TW-ASR-A cards, PCIe 6.0 ×8, ≥ 100 TOPS INT8, AES67 / TDM bridge. Vendor: a speech-accelerator vendor or a custom card with a Jetson-class module. Qty: 2.

ROM card. One TW-ROM-W card, CXL 3.0, ROM capacity for a ≤8B model at 2–4 bits, SRAM 304 MB to 1 GB, signed manifest, TPM-measured. Vendor: custom, with ROM silicon from the ROMA/TOM line or an eMRAM/RRAM vendor. Qty: 1 (can be 2 for redundancy).

DPU cards. Two of the TW-DPU-N cards, 2× 800G RoCE, SIP/TDM gateway, pacing. Vendor: NVIDIA BlueField-3, AMD Pensando, Intel IPU, or a Chinese equivalent. Qty: 2.

NVMe drives. Eight Gen5 U.2 drives, ≥ 30 TB total (for checkpoints, long-context spill, telemetry). Vendor: a standard NVMe vendor (Samsung, Kioxia, Micron, YMTC). Qty: 8.

PSUs. Four 3 kW PSUs, N+1 (12 kW total, 9.6 kW *usable). Vendor: a standard PSU vendor. Qty: 4.

Fans. Eight fan modules, hot-swap, N+1. Qty: 8.

Cabling. Power cables, RoCE cables (2× 800G per DPU, so 4 cables total in the reference *configuration), telephony trunk cables (2× SIP per DPU, 4 total), management cables. Qty: as required.

The reference configuration is one node. The fleet is N nodes on an 800G RoCE fabric with an optical supernode for >64-card scale-out and an SBC for telephony ingress.

The BOM is honest about power: the four LLM cards at 600 W each is 2.4 kW, the two ASR cards at 150 W each is 300 W, the ROM card at 150 W is 150 W, the two DPU cards at 300 W each is 600 W, the host card at 500 W is 500 W, the NVMe drives at 10 W each is 80 W, the fans at 50 W each is 400 W. Total: 4.43 kW, well within the 9.6 kW usable envelope. The power headroom is deliberate — it is the ten-year horizon, and the chassis must be able to hold the next generation of cards without a chassis swap.

The BOM is also honest about cost: the chassis and backplane are the capital cost, the cards are the operating cost, and the cards are replaced every five years while the chassis is replaced every ten. The total cost of ownership over ten years is the chassis plus two generations of cards. This is the daughter-card promise realized in accounting.

───

End of Part Five. Running total: approximately 57,000 words.

───

THINKWORKS — PART FIVE ENGINEERING PACKAGE

Assembly, Firmware, and the BOM as Code

Repository additions

stackalign/thinkworks/
├── assembly/
│   ├── __init__.py
│   ├── chassis_check.py              # pre-assembly checks
│   ├── backplane_config.py           # switch config generator
│   ├── card_check.py                 # per-card interface contract check
│   └── bringup.py                    # end-to-end bring-up
├── bom/
│   ├── __init__.py
│   ├── models.py                     # BOM records
│   ├── reference_sku.py              # the reference configuration
│   └── validate.py                   # BOM consistency + power check
├── masterprompts/
│   ├── 24-chassis-assembly.md
│   ├── 25-backplane-config.md
│   ├── 26-card-integration.md
│   └── 27-bom-management.md
├── recipes/
│   ├── 14-assemble-chassis.md
│   ├── 15-configure-backplane.md
│   ├── 16-provision-weight-hierarchy.md
│   └── 17-build-the-bom.md
└── docs/
    ├── hardware/
    │   ├── interface-contract.md     # the card interface contract
    │   └── assembly-runbook.md
    └── design/
        └── adr/
            └── 0009-chassis-ten-year-horizon.md


Masterprompts

MP-24 — Chassis Assembly

You are the assembly engineer on ThinkWorks.
Input: docs/hardware/interface-contract.md, assembly/chassis_check.py.
Produce:
1. assembly/chassis_check.py: a pre-assembly check that verifies the chassis
   is the 4U reference, the backplane is seated, the PSUs are N+1, the fan
   wall is populated, and the BMC is reachable. Returns a CheckResult with
   pass/fail and the failing reasons.
2. assembly/bringup.py: a bring-up sequence that takes a bare chassis to a
   running node: power on -> BMC check -> backplane firmware check ->
   host card insert -> host boot -> ASR cards insert -> LLM cards insert ->
   ROM card insert -> DPU cards insert -> fabric check -> attestation check.
   Each step has an exit condition and a rollback (remove the card).
3. A runbook in docs/hardware/assembly-runbook.md that a technician can
   follow without reading the code.

Constraints: every step is idempotent; a failed step can be retried without
re-doing the previous steps. No step requires a power cycle of the whole
chassis (hot-swap is the point).
Acceptance: `make bringup` takes a bare chassis to a running node in one
command; `make bringup --check-only` reports what is missing.


MP-25 — Backplane Configuration

You are the backplane firmware engineer on ThinkWorks.
Input: docs/design/adr/0003-tdm-inspired-pacing.md, assembly/backplane_config.py.
Produce:
1. assembly/backplane_config.py: a generator that emits the switch
   configuration for the voice traffic class:
   - voice class: strict priority, bandwidth reservation 200 GB/s (of the
     800G fabric), shallow queues (depth 8), low-latency arbitration
   - telemetry class: best-effort, deep queues (depth 256), weighted fair
   - management class: best-effort, deep queues, throttled
   - default class: best-effort
2. A verifier that reads back the switch config and checks it matches the
   expected config. A mismatch is a boot failure (attestation).
3. The switch config is part of the backplane firmware measurement; its
   hash is recorded in a TPM PCR.

Constraints: the voice class is the ONLY strict-priority class. Everything
else is best-effort. The bandwidth reservation is a *minimum*, not a
*maximum* — the voice class can use more if the fabric is idle.
Acceptance: the config round-trips through the verifier; a modified config
fails attestation.


MP-26 — Card Integration

You are the integration engineer on ThinkWorks.
Input: docs/hardware/interface-contract.md, assembly/card_check.py.
Produce:
1. assembly/card_check.py: for each card type (ASR, LLM, ROM, DPU, HOST),
   a check that the card meets its interface contract:
   - PCIe 6.0 ×16 (LLM) or ×8 (ASR, DPU, HOST) link up at the expected
     width and speed
   - CXL 3.0 (ROM) link up and memory region exposed
   - sideband (SMBus, presence, power good) reports the card present and
     healthy
   - firmware version is in the accepted range
   - attestation measurement matches the expected PCR
2. A card registry that tracks which cards are in which slots, with
   serial numbers, firmware versions, and PCRs. Persisted in the control
   plane and exported via the API.
3. A "card rejected" path: a card that fails the contract is marked
   rejected and the slot is disabled; the node can still serve on the
   remaining cards.

Constraints: a rejected card is never silently used. The node logs the
rejection with the failing check.
Acceptance: inserting a card with a wrong firmware version is rejected with
a clear error; the rest of the node keeps serving.


MP-27 — BOM Management

You are the BOM engineer on ThinkWorks.
Input: bom/reference_sku.py, docs/hardware/bom.md.
Produce:
1. bom/models.py: a BOM record is a dataclass with: subsystem, part_number,
   vendor, quantity, unit_cost, power_w, lead_time_days, notes.
2. bom/reference_sku.py: the reference SKU from Chapter 26, with all
   subsystems. Costs and part numbers are placeholders; the structure is
   the deliverable.
3. bom/validate.py: checks that (a) the power sum is within the chassis
   envelope, (b) every card has a matching slot, (c) the lead times are
   consistent (the critical-path item's lead time dominates), (d) the
   vendor list has no single points of failure where the design requires
   dual sourcing.

Constraints: the BOM is data, not code. The validator is code, the BOM is
a data file. Changing the BOM does not require changing the code.
Acceptance: `make bom-check` reports the power sum, the critical path, and
any single-source warnings.


Code

bom/validate.py

python
"""Validate the ThinkWorks BOM against the chassis envelope and the design rules."""
from __future__ import annotations

from dataclasses import dataclass, field

@dataclass
class BomLine:
    subsystem: str
    part_number: str
    vendor: str
    quantity: int
    power_w: float = 0.0
    lead_time_days: int = 0
    dual_source_required: bool = False
    notes: str = ""

@dataclass
class BomValidation:
    power_total_w: float
    power_limit_w: float
    power_ok: bool
    critical_path_days: int
    single_source_warnings: list[str] = field(default_factory=list)
    slot_ok: bool = True

def validate(lines: list[BomLine], chassis_psu_kw: float = 12.0,
             usable_fraction: float = 0.8) -> BomValidation:
    power_total = sum(l.power_w * l.quantity for l in lines)
    power_limit = chassis_psu_kw * 1000.0 * usable_fraction

    by_subsystem: dict[str, list[BomLine]] = {}
    for l in lines:
        by_subsystem.setdefault(l.subsystem, []).append(l)

    warnings: list[str] = []
    for l in lines:
        if l.dual_source_required:
            vendors = {x.vendor for x in by_subsystem[l.subsystem]}
            if len(vendors) < 2:
                warnings.append(
                    f"{l.subsystem}: dual source required but only "
                    f"{sorted(vendors)} found"
                )

    critical = max((l.lead_time_days for l in lines), default=0)
    return BomValidation(
        power_total_w=power_total,
        power_limit_w=power_limit,
        power_ok=power_total <= power_limit,
        critical_path_days=critical,
        single_source_warnings=warnings,
    )


assembly/backplane_config.py

python
"""Generate and verify the backplane switch configuration."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

@dataclass
class TrafficClass:
    name: str
    priority: str          # "strict" | "weighted" | "best_effort"
    min_bandwidth_gb_s: float
    queue_depth: int
    weight: int = 1

@dataclass
class SwitchConfig:
    traffic_classes: list[TrafficClass] = field(default_factory=list)
    fabric_bandwidth_gb_s: float = 800.0

VOICE_CLASS = TrafficClass(
    name="voice", priority="strict", min_bandwidth_gb_s=200.0, queue_depth=8
)
TELEMETRY_CLASS = TrafficClass(
    name="telemetry", priority="weighted", min_bandwidth_gb_s=50.0,
    queue_depth=256, weight=1
)
MANAGEMENT_CLASS = TrafficClass(
    name="management", priority="best_effort", min_bandwidth_gb_s=0.0,
    queue_depth=256, weight=1
)
DEFAULT_CLASS = TrafficClass(
    name="default", priority="best_effort", min_bandwidth_gb_s=0.0,
    queue_depth=256, weight=2
)

def expected_config() -> SwitchConfig:
    return SwitchConfig(
        traffic_classes=[VOICE_CLASS, TELEMETRY_CLASS, MANAGEMENT_CLASS, DEFAULT_CLASS],
        fabric_bandwidth_gb_s=800.0,
    )

def verify(actual: SwitchConfig) -> tuple[bool, list[str]]:
    exp = expected_config()
    errors: list[str] = []
    if actual.fabric_bandwidth_gb_s != exp.fabric_bandwidth_gb_s:
        errors.append(
            f"fabric bandwidth {actual.fabric_bandwidth_gb_s} != "
            f"{exp.fabric_bandwidth_gb_s}"
        )
    actual_by_name = {c.name: c for c in actual.traffic_classes}
    for c in exp.traffic_classes:
        a = actual_by_name.get(c.name)
        if a is None:
            errors.append(f"missing traffic class {c.name}")
            continue
        if a.priority != c.priority:
            errors.append(f"{c.name}: priority {a.priority} != {c.priority}")
        if a.min_bandwidth_gb_s != c.min_bandwidth_gb_s:
            errors.append(
                f"{c.name}: min bandwidth {a.min_bandwidth_gb_s} != "
                f"{c.min_bandwidth_gb_s}"
            )
        if a.queue_depth != c.queue_depth:
            errors.append(f"{c.name}: queue depth {a.queue_depth} != {c.queue_depth}")
    # Only the voice class may be strict-priority.
    strict = [c.name for c in actual.traffic_classes if c.priority == "strict"]
    if strict != ["voice"]:
        errors.append(f"strict-priority classes must be ['voice'], got {strict}")
    return (len(errors) == 0, errors)

def config_hash(cfg: SwitchConfig) -> str:
    import hashlib
    import json
    blob = json.dumps(asdict(cfg), sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(blob).hexdigest()


Recipes

Recipe 14 — Assemble the chassis

1. Unpack the 4U chassis. Inspect the backplane seating: it should be fully seated, with no visible gap between the board and the chassis standoffs. Inspect the PSUs: four should be present, all seated. Inspect the fan wall: eight fan modules, none missing.
2. Connect the management port to the management network. Power on. Wait for the BMC to boot (~90 s). Log in to the BMC web UI or use ipmitool / Redfish.
3. Run the pre-assembly check from the BMC: thinkworks-bringup check-chassis. It should report: chassis OK, backplane OK, PSU N+1 OK, fans OK.
4. Insert the host card (TW-HOST-C). Wait for the BMC presence detect. The card's LED should go from off to amber (powered, not booted). The BMC should list the card in GET /redfish/v1/Chassis/1/PCIeDevices.
5. Power on the host card from the BMC. Wait for POST. The host should appear on the management network. Log in to the host.
6. From the host, run thinkworks-fabric verify — it should report the backplane switch is up and the expected traffic classes are configured. If not, the backplane firmware needs to be re-applied (Recipe 15).
7. Insert the ASR cards (2×), LLM cards (4×), ROM card (1×), DPU cards (2×). Each card should hot-detect; the BMC should list it; the card's firmware should boot and report healthy via SMBus.
8. Run thinkworks-bringup check-all. It should report: all cards present, all firmware versions in range, all attestation PCRs matching. Any red card is rejected and the slot is disabled — do not force it.

Exit condition: all cards present, all firmware in range, all attestations pass.

Recipe 15 — Configure the backplane

1. On the host, generate the expected switch config: python -m assembly.backplane_config print. Save it.
2. Apply the config to the backplane: thinkworks-fabric apply --config switch-config.json. The command reads back the config after applying.
3. Verify: thinkworks-fabric verify. It should report strict-priority classes: ['voice'], voice min bandwidth: 200 GB/s, fabric bandwidth: 800 GB/s.
4. If verification fails, the config was not applied correctly or the switch firmware rejected it. Do not proceed. Read the switch's error log via the backplane firmware's CLI.
5. Record the config hash in the node's manifest: thinkworks-fabric hash and add it to docs/ops/backplane-hashes.md (the versioned list of accepted backplane config hashes).

Exit condition: the config round-trips, the hash is recorded, the voice class is the only strict-priority class.

Recipe 16 — Provision the weight hierarchy

This is the combines Recipe 02 (weight ROM) with the operational hierarchy.

1. Confirm the ROM card is present and attested: thinkworks weights status --card tw-rom-w-0. It should report manifest: <hash>, verified: true.
2. Confirm the ROM manifest declares the model, the quantization, the source checkpoint, and the quality deltas (Recipe 02).
3. Confirm the SRAM adapter cache is empty: thinkworks adapters list --card tw-rom-w-0. It should report [].
4. Confirm the LLM cards are bound to the ROM card via CXL: thinkworks weights bind --llm-cards 0,1,2,3 --rom-card 0. It should report bound: 4.
5. Open one test call. The first decode step should not fetch from HBM for the base weights; check thinkworks weights stats --card tw-rom-w-0 — the rom_reads counter should increment and hbm_rom_fallback_reads should stay zero.
6. If hbm_rom_fallback_reads increments, the CXL binding is wrong or the ROM read is failing; the runtime is falling back to an HBM copy. Do not accept this — the whole point of the ROM card is that the base weights are not read from HBM.

Exit condition: ROM reads increment, HBM fallback reads stay at zero, one test call completes within the latency budget.

Recipe 17 — Build the BOM

1. Open bom/reference_sku.py. Fill in the part numbers, vendors, quantities, and unit costs from the current quote.
2. Run make bom-check. It reports the power sum, the power limit, whether the power fits, the critical path (max lead time), and any single-source warnings.
3. If power does not fit, reduce the LLM card count or choose a lower-TDP card. Do not raise the chassis PSU envelope — the 4× 3 kW PSUs are the ten-year budget.
4. If a single-source warning fires for a subsystem that the design marks dual-source-required, find a second vendor or document a waiver in docs/design/adr/. The waiver is a decision, not an oversight.
5. Publish the BOM: make bom-publish. The BOM is written to bom/published/<date>.json and referenced by the fleet's Terraform.

Exit condition: make bom-check passes, the critical path is documented, and the BOM is published.

───

PART SIX

OPERATIONS AND THE LONG NOW
