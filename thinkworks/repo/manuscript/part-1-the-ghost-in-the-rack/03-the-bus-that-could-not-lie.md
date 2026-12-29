# Chapter 3

## The Bus That Could Not Lie

An ISA bus is a terrible thing by modern standards, and we should be honest about that before we romanticize it.

The Industry Standard Architecture bus — the ISA bus — grew out of the IBM PC's 8-bit expansion bus and was extended to 16 bits with the AT in 1984. It ran at a clock of about 8 megahertz, and in its 16-bit form it could move on the order of 8 megabytes per second in theory and rather less in practice. It had no configuration autodetection worth the name (Plug and Play came later and was imperfect), no hot-swap, no error correction, no serious isolation, and an addressing scheme that made anyone who had ever used a real minicomputer bus wince.

By 1995, when the telephony appliance patent was filed, the ISA bus was already old. PCI had arrived in the early 1990s and was obviously the future. A machine built in 1995 on an ISA bus was, from the perspective of a computer architect, a machine built on a bus that had been superseded.

And yet.

The 1995 patent describes an ISA-bus machine, and we should not read that as a failure of imagination. We should read it as a statement about what the machine was for. The ISA bus had three properties that mattered enormously to an appliance builder, and they matter again now.

First, it was passive. This is the crucial one. The ISA bus was a passive backplane. It had no switch, no fabric manager, no firmware negotiating with endpoints. It was wires and slots. The devices on it were peers on a shared electrical medium, and the machine's behavior was determined by what you plugged in. There was no hidden layer deciding who got to talk. If you plugged in a card, the card was there, in a way that modern PCIe devices are not simply "there" — they are present, but their presence is mediated by a switch hierarchy, a root complex, a BIOS, an operating system, a driver stack. The ISA card's presence was physical and immediate.

We are going to argue that this passivity is a virtue, and we are going to be accused of nostalgia, so let us be precise about what we mean. The value of a passive backplane is not that it is fast. It is that it is predictable and inspectable. A passive backplane has no hidden arbitration. Its worst-case behavior is a property of its wiring and its slots. When you debug a timing problem on a passive backplane, you are debugging a physical system. When you debug a timing problem on a PCIe switch fabric, you are debugging a software system that has been implemented in silicon, with its own queues, its own arbitration policies, its own credit schemes, and its own undocumented behaviors.

Second, it was boring. The ISA bus was so well understood that it was taught in undergraduate courses. Every timing diagram was in the textbook. This meant that when a device misbehaved, you knew where to look. It also meant that the worst case was known. There was no scenario in which the bus would suddenly do something clever and surprise you. The bus that could not lie was the bus that had no capacity for cleverness.

Third, it was deterministic in a way that mattered for the daughter cards. The speech-recognition daughter cards of the era were not passive devices. They had their own processors, their own memory, their own firmware. They did their work locally and presented results over the bus. The bus's job was to be predictable enough that the card's local timing budget could be honored. The card did not need the bus to be fast. It needed the bus to be reliable in its slowness — to take the same amount of time every time, so that the card could plan around it.

This is the insight that modern AI servers have lost, and it is worth stating as a general principle:

A deterministic slow interconnect can be better than a fast nondeterministic one, if the system's timing is designed around it.

A modern AI server is built on the opposite principle. PCIe is fast — very fast, and getting faster, with PCIe 6.0 moving on the order of hundreds of gigabytes per second across a x16 link. CXL adds cache-coherent memory semantics across the same physical layer. These are extraordinary achievements of engineering. But they are fast nondeterministic interconnects. The latency of a PCIe transaction depends on queue depths, credit availability, arbitration, the state of the switch, the number of hops, and the behavior of every other device on the fabric. Under load, the latency varies. It varies in ways that are hard to bound and harder to predict.

For a document-retrieval workload, variable latency is fine. For a telephone call, variable latency is the enemy. And for an LLM serving a voice conversation, variable latency is the enemy in exactly the same way, because the conversation has a rhythm and the rhythm is the product.

So what do we do? We do not build ThinkWorks on an ISA bus. That would be absurd — the bandwidth is off by five orders of magnitude and the model is not a 1995 speech recognizer. We build it on PCIe 6.0 and CXL 3.0, because that is what exists and because the bandwidth is needed. But we build it with the posture of the ISA machine: a passive backplane where possible, a design that treats determinism as a first-class requirement, a scheduling layer that imposes TDM-like guarantees on top of a fabric that does not natively provide them.

This is the architectural move that runs through the entire book, so let us name it clearly. We call it TDM-inspired pacing. The idea is simple to state and hard to implement: we take the nondeterministic PCIe/CXL fabric and we pace it. We reserve bandwidth. We bound queue depths. We schedule the hot-path transactions on a slot-based calendar, the way TDM schedules telephone channels, and we treat the remaining bandwidth as best-effort for everything else (telemetry, checkpoints, management). The hot path gets a promise; the cold path gets the leftovers. The promise is enforced by the DPU and by the accelerator's own scheduling, not merely by hoping that the fabric behaves.

This is not a new idea in networking — it is essentially what deterministic networking and time-sensitive networking have been doing for years, and it is what RoCE's congestion control and pacing mechanisms gesture toward. What is new is applying it all the way up to the inference scheduler, so that the language model's token generation is itself a scheduled, paced, bounded-latency activity rather than a best-effort batch job that happens to be fast when the machine is quiet.

The 1995 machine got this for free because its bus was slow enough and its workload was small enough that determinism was the default. We have to pay for it now, in complexity and in silicon, because we have chosen speed over predictability and we need both.

There is one more lesson from the ISA bus, and it is about modularity.

The daughter-card model is the thing that everyone remembers about the 1995 machine, and it is the thing that survives most cleanly into ThinkWorks. The machine was not a monolith. It was a chassis and a backplane and a set of cards, and the cards could be swapped. If you needed more speech channels, you added a card. If a card failed, you replaced it. If a new recognizer came along, you upgraded the card and left the rest of the machine alone.

This is a profound statement about where change lives in a system. In a monolithic machine, change is a property of the whole machine — you upgrade the firmware, you replace the box, you redeploy the fleet. In a modular machine, change is a property of the card. The chassis is stable. The backplane is stable. The power supply is stable. The cards evolve. This is why the 1995 machine could be upgraded for years without being replaced, and it is why ThinkWorks is designed the same way.

The modern AI server has partly forgotten this. Accelerators are modular in the sense that you can plug different GPUs into different slots, but the chassis is increasingly designed around a specific accelerator generation, with specific power and cooling and fabric requirements, and the software is increasingly designed around a specific accelerator's programming model. The result is that upgrading the accelerator often means upgrading the chassis, and upgrading the chassis often means upgrading the whole rack, and the promise of modularity is quietly broken.

ThinkWorks takes the 1995 promise seriously: the chassis is a ten-year object. The backplane is a ten-year object. The power and cooling are sized for a range of cards, not a specific one. The cards are the five-year objects, and they are hot-swappable, and they can come from different vendors with different silicon as long as they meet the interface contract.

We will specify that contract in Part Five. For now, the point is philosophical: the bus that could not lie was also the bus that let you change your mind about the cards, one card at a time.
