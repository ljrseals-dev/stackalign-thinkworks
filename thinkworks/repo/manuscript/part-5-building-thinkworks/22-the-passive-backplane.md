# Chapter 22

## The Passive Backplane

The passive backplane is the part of ThinkWorks that most obviously descends from the 1995 machine, and it's the part that most obviously changes the machine's character. So let's get precise about what "passive" means in 2026.

In 1995, "passive" meant: no switch, no fabric manager, no firmware negotiation. The backplane was wires. A card's presence was physical. The machine's behavior was what you plugged in.

In 2026, "passive" cannot mean that, because a modern accelerator needs a switch fabric to talk to the other accelerators and to the host. There is no world in which six accelerators share a backplane without a fabric. So "passive" in 2026 means something narrower and more precise:

The backplane is passive in the sense that the switch fabric is a fixed, inspectable, versioned component of the backplane, not a hidden software layer above it. The switch has a configuration. The configuration is in the backplane's firmware. The backplane's firmware is measured at boot. The switch's behavior is a property of the backplane, not a property of the host operating system.

This is the crucial move, and it's the thing that makes the 2026 passive backplane a direct descendant of the 1995 one rather than a modern server wearing a nostalgic hat. The 1995 ISA backplane was inspectable — its behavior was a property of its wiring. The 2026 PCIe/CXL backplane is inspectable — its behavior is a property of its switch configuration, which is versioned and measured. The mechanism is different. The discipline is the same.

Here's what that means concretely for the design.

The backplane has a switch. The switch is a PCIe 6.0 / CXL 3.0 switch — the kind of part that Broadcom, Microchip, and Marvell sell. The switch has a configuration, and the configuration is not the default. The default is a best-effort fabric: all traffic is equal, all queues are shallow, all arbitration is fair. The ThinkWorks configuration is the opposite of that: the voice path gets a strict-priority queue with a bandwidth reservation, and everything else gets best-effort. This is the TDM-inspired pacing from ADR 0003, and it's implemented on the backplane, not on the host.

Let me be very precise about why this matters, because it's easy to say "we configure the switch" and gloss over the fact that this is the whole point.

A modern PCIe switch has traffic classes. The PCIe specification defines virtual channels and traffic classes, and the switch supports per-traffic-class arbitration. The default configuration is all classes are best-effort. The ThinkWorks configuration is the voice class is strict-priority with a bandwidth reservation, and the other classes are best-effort. The switch enforces this. The host cannot change it, because the host doesn't have the config register access. The backplane firmware owns the configuration.

This is the determinism the 1995 TDM machine had, recreated on a modern fabric. The 1995 TDM machine had a slot calendar enforced by the telephone network, not by the host. The ThinkWorks backplane has a traffic-class calendar enforced by the switch, not by the host. The host can't break the promise, because the host doesn't control the promise. The backplane does.

This is the architectural decision that makes ThinkWorks a machine rather than a pile of parts. It's the decision that says: the machine's promises are properties of the machine, not properties of the software running on the machine. The 1995 machine had this property. Most modern machines don't. ThinkWorks does.

Now, the mechanical and electrical design of the backplane.

The backplane is a passive board in the physical sense: it has no active components except the switch ASIC. The switch ASIC is a single chip on the backplane, with 14 slots connected to it via PCIe 6.0 lanes. The lanes are routed on the backplane, and the routing is short — the backplane is deep enough to hold the cards and the switch is central, so the longest trace is about 400 mm. At PCIe 6.0 speeds (64 GT/s per lane, PAM4 signaling), 400 mm is long and requires retimers — signal conditioning chips that re-drive the signal. The backplane has retimers on the long traces. The retimers are transparent — they don't add traffic classes, they just re-drive the signal. The switch is the only component that classifies traffic.

The power to the slots is delivered by the backplane. Each slot has a power envelope: full-length ×16 slots get up to 600 W (the PCIe 6.0 spec's high-power tier), full-length ×8 slots get up to 300 W, half-length slots get up to 75 W. The total power to the backplane is 12 kW from the four PSUs, and the sum of slot envelopes exceeds that, which means the actual draw is bounded by the cards you install, not by the slot envelopes. This is fine — the PSUs are sized for the maximum configuration and the actual configuration is whatever the cards draw. The BMC monitors the total and throttles if the draw exceeds the PSU envelope (this is a safety feature, not a performance feature).

The fans are on the backplane. The fan wall is four modules of two fans each, eight fans total, hot-swap, N+1. The airflow is front-to-back, with baffles between slots to prevent air bypass around empty slots. The BMC controls the fan speed based on the inlet temperature and the card temperatures (the cards report their own temperatures via sideband signals). The fan wall is sized for the maximum card class at 35 °C inlet, with derating above 30 °C (the fan wall can cool the full card class to 30 °C; above that, the card must reduce TDP).

The sideband signals are the control signals that are separate from the PCIe lanes. They include:

· SMBus — for out-of-band management of the cards (firmware version, temperature, power, presence).
· JTAG — for in-circuit debugging and boundary scan (used rarely, in bring-up).
· Presence detect — a pin that grounds when a card is fully seated (the BMC uses this to know which cards are present).
· Power good — a pin that asserts when the slot power is stable (the card uses this to know when it can boot).
· PERST# — the PCIe reset signal (per-slot, controlled by the BMC).

The sideband signals are the reason the backplane can be passive in the 2026 sense. The sideband is separate from the hot path, and it's owned by the BMC, not the host. The BMC can reset a card, read its temperature, measure its firmware, and attest it — without the host being involved. This is the security boundary.

The backplane firmware is measured at boot. The measurement is recorded in a TPM PCR. The expected measurement is in the node's manifest (the same manifest that carries the weight ROM PCR). If the measurement doesn't match, the node fails attestation and cannot serve. This is the measured boot chain from ADR 0006, extended to the backplane.

The backplane is not a commodity part in the strict sense — it's a custom board, designed for ThinkWorks, manufactured by a contract manufacturer. But it's not exotic — the components (switch ASIC, retimers, fan controllers, BMC, TPM) are off-the-shelf parts, and the design is standard PCIe/CXL with the traffic-class configuration being the interesting part. The chassis is a frame; the backplane is the frame's frame; the cards are the contents. The design is layered so that each layer can be changed without changing the other layers.

This is the architectural inheritance from the 1995 ISA bus. The ISA bus was passive and inspectable and deterministic. The ThinkWorks backplane is passive (in the 2026 sense), inspectable (the config is versioned and measured), and deterministic (the voice class is strict-priority with a bandwidth reservation). The technology is different. The discipline is the same. That's the whole point of the book.
