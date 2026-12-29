# Chapter 21

## The Chassis Brief

Here's the thing about a chassis: it's the part of the machine that outlives everything else, and it's the part everyone tries to cheap out on.

A chassis is a metal box with slots, a power supply, a fan wall, and a backplane. It has no software. It has no roadmap. It does not get a press release. And yet it is the only part of the machine whose lifetime is measured in decades, and the accelerators it holds will be obsolete in five years, and the card that holds the weight ROM will be swapped twice before the chassis is retired, and the ASR cards will be replaced every time a better recognizer comes along. The chassis is the constant, and the cards are the variables, and the design discipline is to make the constant generous enough that the variables can change.

The 1995 machine understood this. Its chassis was a 19-inch rack box with a passive backplane and a power supply sized for its daughter cards. The chassis was not the interesting part; the daughter cards were. The chassis was the platform. The daughter cards were the product.

ThinkWorks is a 4U chassis. Not 2U, not 8U. The 4U is a deliberate choice and I want to defend it because it looks like a compromise and it's actually a design decision.

2U is what the hyperscalers use for their inference fleets, because 2U maximizes cards per rack unit and the hyperscaler's bottleneck is rack floor space in a datacenter they are renting by the megawatt. The 2U chassis is optimized for density. But density comes at a price: 2U limits card height, which limits heatsink size, which limits TDP, which limits the card class you can install. A 2U chassis is a specific machine for a specific workload, and it is the right answer for a hyperscaler with a fixed workload and a fixed card.

8U is what the training fleets use, because training cards are physically enormous and the power and cooling budget is enormous and the chassis is basically a truck for the cards. 8U is optimized for maximum card class. It is the right answer for a search node, and ThinkWorks's search node type uses an 8U chassis (not specified in this book's reference SKU; it's a separate line).

4U is the appliance answer. It's big enough to hold the cards with proper heatsinks and proper airflow. It's small enough to rack in a standard cabinet. It's tall enough to hold a full-height, full-length card in every slot. And it has enough faceplate for the ports the appliance needs: the two 800G RoCE ports, the telephony gateway ports, the management port, and the six hot-swap drive bays that the voice path uses for the ASR and LLM checkpoints.

The 4U chassis is not a compromise between 2U and 8U. It's a different point in the design space: the appliance point. It says: this machine is not a datacenter density play and it is not a training truck. It is a thing that sits in a rack and does one job well for a decade.

Now, the brief for the chassis is a document, and the document is short because the requirements are short. Here it is, in full:

ThinkWorks Chassis Brief (v1)

The chassis is a 4U, 19-inch rack-mount enclosure with:

· 14 slots on a passive backplane: 6 full-length ×16, 4 full-length ×8, 2 full-length ×4, 2 half-length ×8 (management/telemetry).
· A passive backplane — PCIe 6.0 / CXL 3.0 switch fabric on the backplane, with the switch configurable by the DPU for traffic-class pacing (ADR 0003).
· 4× 3 kW PSUs, N+1, hot-swap, with 12 kW total capacity and 80% usable (9.6 kW) for the cards and hosts.
· Front-to-back airflow, 600 CFM, with per-slot baffles to prevent air bypass around empty slots.
· Hot-swap for every card and every PSU and every fan module.
· Inlet temperature 10–35 °C, with a derating curve above 30 °C (the fan wall can cool the full card class to 30 °C; above that, TDP must be reduced).
· Mechanical: 4U, 19-inch, 800 mm deep, with sliding rails, cable management arm, and front-to-back service access.
· A BMC on the management slot, with Redfish, IPMI, and a TPM 2.0 on the SPI bus.
· No card in the chassis is required to be from a specific vendor. The chassis is compatible with any card that meets the interface contract in Chapter 22.

The brief is short because the interesting design is in the backplane, the cards, and the weight hierarchy. The chassis is the frame. The frame is the thing you build generously so you never have to think about it again.

The cost of the chassis is not the point. The point is that the chassis is a ten-year object and it must be sized for the ten-year envelope, not the three-year envelope. That means the power supply is sized for the cards the chassis will hold in year ten, not the cards it holds in year one. That means the fan wall is sized for the highest card class, not the current card class. That means the backplane has more lanes than the current cards need, not the exact number the current cards need. The chassis is over-provisioned on purpose, because the cards are the thing that changes and the chassis is the thing that doesn't.

This is the 1995 lesson, restated. The 1995 chassis was over-provisioned for its era. It had slots that weren't filled. It had power that wasn't used. It had ISA when PCI was already here. The over-provisioning was the point — it was what let the machine be upgraded for years without being replaced. We are doing the same thing, at modern scale, with a conscious ten-year horizon.
