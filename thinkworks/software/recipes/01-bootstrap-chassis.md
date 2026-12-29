# Recipe 01 — Bootstrap the chassis

1. Unbox 4U chassis; verify passive backplane and N+1 PSUs.
2. Power on; confirm backplane via Redfish.
3. Insert host, ASR, LLM, ROM, DPU cards (hot-detect).
4. Run fabric check: thinkworks-fabric-ctl verify.
5. Record serial numbers for ROM manifest.

Exit: all cards detected, fabric up, no red LEDs.
