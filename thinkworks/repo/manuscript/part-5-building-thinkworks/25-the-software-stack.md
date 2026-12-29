# Chapter 25

## The Software Stack

The software stack is the place where the architecture becomes a machine. The hardware is the body; the software is the nervous system. And the software stack is the place where the 1995 pattern is most at risk of being lost — because modern software wants to be general, and the 1995 machine wants to be specific.

Let's be precise about what the software stack is, layer by layer, and what each layer is allowed to do.

Layer 0 — Firmware. The card firmware (secure-boot, BMC, card *microcode), the backplane firmware (switch config), the TPM attestation. This layer is measured and immutable. It owns the sideband and the pacing configuration. The host cannot change it.

Layer 1 — The runtime. The inference engine (vLLM-class serving), the batch policy (hard cap), the pacer (TDM calendar), the voice pipeline (ASR client, LLM client, TTS client), the telephony gateway adapter. This layer is the hot path. It runs on the host CPU and the cards cooperatively. It must not have a queue in the hot path — the pacer is the only scheduler.

Layer 2 — The control plane. The API server, the scheduler (session → node assignment), the tenant management, the adapter management, the node registry. This layer is not in the hot path. A control-plane outage must not interrupt in-flight sessions. The control plane is allowed to be slow.

Layer 3 — The observability. OpenTelemetry instrumentation, Prometheus metrics, the SLO gate, the dashboards, the alerting. This layer is not in the hot path. It reads the metrics and makes decisions about releases. It is the thing that turns the machine into a fleet.

Layer 4 — The orchestration. Kubernetes with device plugins, the Helm chart, the Terraform modules. This layer is the deployment and lifecycle. It is not in the hot path. It is the thing that turns the fleet into a product.

The key architectural rule is: only Layer 1 is in the hot path, and Layer 1 must not depend on Layers 2-4. The pacer is the scheduler; the pacer is not Kubernetes; the pacer is not the control plane; the pacer is the pacer. This is the 1995 lesson — the host was a controller, not a scheduler of the hot path. The pacer is the 1995 TDM interface, reincarnated as software.

The second rule is: the inference engine must be replaceable. The vLLM-class engine is a dependency of Layer 1, and it must be swap-able without changing the pacer or the voice pipeline. This is why the runtime is a thin wrapper around the engine, not the engine itself. The wrapper enforces the batch cap and the latency budget; the engine does the matrix multiplies. If a better engine arrives, it replaces the engine, not the wrapper.

The third rule is: the compiler is LLVM/MLIR-based lowering to the card ISAs. The LLVM point from the user's original brief is the compiler point: the model is expressed in a high-level IR, and the compiler lowers it to the card ISA (CUDA, ROCm, CANN, MXMACA, *etc.) via MLIR. The card is the target; the compiler is the thing that makes the card replaceable. The 1995 machine did not have a compiler layer — the daughter cards were hand-coded — but the 1995 machine did not have to support multiple card vendors. ThinkWorks does, and the compiler is the cost of that support.

The fourth rule is: the software stack is open (Apache-2.0) and the hardware interfaces are documented. This is the 1995 lesson about the ISA bus: the bus was inspectable because its timing diagrams were in the textbook. The ThinkWorks backplane and card interfaces must be equally inspectable — the interface contract is a document, and the document is public. This is what lets a second vendor build a compatible card, and what lets a customer audit the machine.

The software stack is not the whole book; it is the thing that makes the book a machine. The hardware is the body; the software is the nervous system; the pacing is the reflex; the attestation is the immune system; the SLO gate is the conscience. All of it exists to serve the promise: a caller hears a response within 300 milliseconds, 99 times out of 100.
