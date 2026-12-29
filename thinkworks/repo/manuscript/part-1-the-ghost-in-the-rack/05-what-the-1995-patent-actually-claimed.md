# Chapter 5

## What the 1995 Patent Actually Claimed

We have been circling the patent. Now let us read it, as carefully as we can, and see what it actually says.

The patent, as described in the record available to us, claims a 486-based server with an ISA bus, speech-recognition daughter cards, and TDM telephone interfaces. It is a telephony/ASR appliance. We do not have the patent number in front of us in this draft — we will cite it properly in the final edition — and we are therefore going to be careful to describe what the patent does rather than to over-read it. The claims are the claims. Everything else is our interpretation, and we will mark our interpretation as interpretation.

What the patent does, structurally, is describe an appliance in which:

1. A host processor (the 486) coordinates the system but does not do the speech work in the hot path.
2. An expansion bus (the ISA bus) connects the host to the daughter cards.
3. Speech-recognition daughter cards perform the recognition locally, with their own processing and memory.
4. TDM telephone interfaces connect the machine to the telephone network, providing the deterministic slot-based scheduling that a telephone call requires.

That is the whole architecture, and it is a good architecture. It is good for reasons that have nothing to do with 1995 and everything to do with the structure of the problem.

The division of labor is correct. The host does coordination. The cards do the real work. This is the correct division for any system in which the real work has a strict timing budget and the coordination does not. The host can be late; the card cannot. So you put the card's work on the card, with its own local memory and its own local scheduler, and you let the host be the slow, general, flexible thing that it is.

The interface is the promise. TDM is not a convenience. It is the machine's statement about what it will guarantee. Every channel gets its slot. The guarantee is enforced at the interface, not at the application. This means the application does not have to hope for timing; the interface provides timing. This is the deepest lesson of the 1995 machine, and it is the lesson that modern AI serving has not learned.

The modularity is the evolution strategy. The machine changes one card at a time. The chassis is stable. This means the machine can be improved without being replaced, which is the difference between a capital asset and a depreciating liability.

The firmware is the trust anchor. The EPROM is not just storage; it is the physical root of the machine's identity. The machine's most fundamental instructions are burned in, and therefore the machine cannot be fundamentally rewritten by an attacker.

Now, read those four properties and ask: which of them does a modern AI inference server have?

The division of labor? Partially. Modern servers do offload the hot path to accelerators, which is the same idea. But the host is not a coordinator in the 1995 sense; it is a bureaucrat. The modern host runs an operating system, a container runtime, a scheduler, a device driver stack, and an inference engine, and the hot path passes through all of it. The 1995 host ran a small control program and got out of the way. We have added layers, and the layers cost latency and add nondeterminism.

The interface promise? No. Modern AI serving has no TDM. It has HTTP and gRPC and a scheduler that does its best. There is no interface-level guarantee that a request will be served in its slot. There is only a hope that the batching and the caching and the autoscaling will keep up.

The modularity? Partially, and getting worse. Accelerators are pluggable, but the chassis is increasingly designed around a specific accelerator generation, and the software is increasingly designed around a specific accelerator's programming model. The 1995 machine's modularity was architectural; the modern server's modularity is commercial.

The firmware trust anchor? Partially. Modern servers have secure boot and a TPM. But the weights — the thing that makes the machine intelligent — are not burned in. They are downloaded, cached, and served from storage that is managed by software that is managed by an operator who is managed by a cloud console. The machine's intelligence is not a physical property of the machine. It is a service dependency.

The gap between the 1995 patent's four properties and the modern AI server's four properties is the gap that ThinkWorks is built to close. And the way to close it is not to copy the 1995 machine's technology — that would be absurd — but to copy its structure and re-implement each property with modern silicon.

Let us be very explicit about the mapping, because this table is the spine of the whole book:

| 1995 property | 1995 implementation | ThinkWorks implementation |
|---|---|---|
| Division of labor | 486 host + ASR daughter cards | Host CPUs (control plane) + LLM accelerator cards and ASR NPU cards (data plane) |
| Interface promise | TDM telephone interfaces | TDM-inspired pacing on PCIe 6.0 / CXL 3.0, enforced by DPU and accelerator scheduling |
| Modularity | ISA daughter cards, passive backplane | Hot-swap daughter cards on a passive PCIe 6.0 / CXL 3.0 backplane |
| Firmware trust anchor | EPROM firmware | SPI secure-boot ROM + TPM 2.0 measured boot + weight ROM |

And there is a fifth row, which the 1995 patent implies but does not state, and which we add explicitly:

| 1995 implicit property | ThinkWorks implementation |
|---|---|
| Weights close to compute | On-chip weight ROM (ROMA/TOM-style) + SRAM LoRA + HBM3e |

That fifth row is the one that makes ThinkWorks a machine for language models rather than a machine for telephone calls. The 1995 machine's model was a speech recognizer, and it lived on the daughter card because that was where the work was. ThinkWorks's model is a language model, and it lives in the weight ROM and the HBM because that is where the work is. The principle is the same. The silicon is different.

Now, a warning about patents, which we owe the reader because we are about to build a book on top of one.

A patent is not a design document. It is a legal instrument, and it is written to be broad enough to cover and narrow enough to be granted. The 1995 patent's claims are claims about an apparatus; they are not a tutorial in how to build the apparatus well. When we say "the 1995 patent describes a 486-based server with an ISA bus, speech-recognition daughter cards, and TDM telephone interfaces," we are describing what the claims cover, not what the engineers who built the machine necessarily thought was ideal. It is entirely possible that the engineers would have preferred PCI and would have used it if the product cycle had allowed. The patent is a snapshot of a legal position, not a manifesto.

So why do we treat it as a manifesto?

Because the structure it describes is good, independently of whether it was chosen for legal reasons or engineering reasons. The 1995 machine's architecture has the four properties we identified, and those properties are exactly the properties that modern AI serving lacks. Whether the engineers chose them deliberately or fell into them, the properties are there, and they are instructive.

There is also a lesson about accidents in design. The 1995 machine is a machine that got several things right for reasons that may have been mundane — the ISA bus was cheap, the daughter cards were the only way to get the processing power, the TDM interfaces were what the telephone company gave you. The mundane reasons produced a good architecture. This happens more often than we like to admit. The best architectures are often the ones that were forced into coherence by constraints, rather than the ones that were designed into coherence by committee.

ThinkWorks is an attempt to choose the constraints deliberately. We are choosing the passive backplane, the hot-swap cards, the weight ROM, the TDM-inspired pacing, the measured boot. We are choosing them because we believe they are right, not because we are forced into them. And that is a different kind of design — it is riskier, because we could be wrong, and it is more honest, because we have to defend each choice.

The next part of this book is the defense. Part Two is about the physics: the memory wall, the bandwidth budget, the latency promise. Part Three is about the search: Brute Genius, fast weights, the exhaustive method. Part Four is about the silicon: the cloud chips, the Chinese accelerator fleet, the ROMA and TOM architectures, the MRAM and RRAM turn. Part Five is the build: the chassis, the backplane, the cards, the hierarchy, the software, the bill of materials. Part Six is the operation: the SLOs, the security, the upgrade path, and the afterword.

But before we leave the ghost in the rack, let us say plainly what we think the ghost is asking for.

The 1995 machine is asking for a machine that knows what it is. It is asking for a machine whose architecture is a statement of purpose, not a compromise between purposes. It is asking for a machine that keeps its promises at the interface, that puts the work near the data, that burns in its truths, and that changes one card at a time. It is asking for an appliance.

We are going to build one.

───

End of Part One. Running total: approximately 10,000 words.
