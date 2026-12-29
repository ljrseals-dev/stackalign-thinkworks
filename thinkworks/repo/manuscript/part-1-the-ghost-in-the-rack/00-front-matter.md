# Front Matter

PART ONE

THE GHOST IN THE RACK

───

PREFACE

Lewis: This book began with an argument. Someone told me that a 1995 telephony appliance — a 486 server with an ISA bus, speech-recognition daughter cards, and TDM telephone interfaces — was a dead end. A curiosity. Something to be put in a glass case next to the fax machines. My instinct said the opposite. That machine was not a dead end. It was a design brief written thirty years before its time, and nobody had bothered to read it.

Laila: The argument was about what an appliance is. A general-purpose computer asks you to bring everything: your own scheduler, your own latency budget, your own trust chain, your own idea of what "real time" means. An appliance brings those things for you. The 1995 machine knew it was a telephone device. It knew the audio had to arrive on time. It knew the firmware was burned into a chip and would not be argued with. That certainty is a kind of intelligence, and we threw it away for the promise of flexibility.

Lewis: Then large language models arrived and made the loss obvious. We had built machines that could think, and they were bolted into servers that had no idea they were thinking. We put billion-parameter weights in volatile memory and hoped. We ran inference engines written for flexibility on hardware designed for generality, and we called the resulting latency a feature.

Laila: ThinkWorks is our answer. It is a server, a set of daughter cards, a backplane, a weight-storage hierarchy, and a software stack — but more than that, it is a position. It says: the right way to serve machine thought is the way the right way to serve a telephone call was. Deterministically. With the model close. With the trust chain burned in. With the cards swappable and the chassis unchanged.

Lewis: This is a design book. It has circuits in it and it has arguments in it. We have tried to make both honest. Where we do not know a number we say so. Where a claim comes from a patent or a paper, we point at it. Where we are making a bet, we call it a bet.

Laila: It is also a book by two people who disagree. You will see that in the margins. We did not edit it out, because the disagreement is the method. Lewis wants the ROM. I want the SRAM. We fight, and the reader gets the architecture.

───

ACKNOWLEDGMENTS

The authors thank the unnamed engineers of the 1995 patent, whose names are not printed here and whose work is the spine of this book. We thank the ROMA and TOM teams at Shanghai Jiao Tong University, Huiyi Smart, and Microsoft Research Asia, whose results on read-only-memory weight storage gave the abstract 1995 idea a 7-nanometer body. We thank the Tsinghua group working on folded ROM–SRAM compute-in-memory, whose density figure we quote and whose caution we respect. We thank Hanxu Technology for putting embedded MRAM into an edge AI chip and MemSilicon for chasing the RRAM line, and the researchers at Fudan behind it. We thank the maintainers of ljrseals-dev/fast-weights and the Brute Genius search server, whose refusal to be glamorous is exactly what this book needed. We thank the GateGPT and 6502 retrocomputing community, who proved that burning a model into EPROM is possible and also proved how small it must be. We thank SGI for the RealityEngine and NVIDIA for the GeForce 256, two 1990s machines that understood the future better than their owners. And we thank StackAlign for the name and the patience.

Errors are ours. The disagreement is ours too.

───

CONTENTS

PART ONE — THE GHOST IN THE RACK (10,000 words)

1. The Machine That Knew What It Was — 2,000
2. A Short History of the Telephone Call — 2,000
3. The Bus That Could Not Lie — 2,000
4. EPROM and the Idea of Burned-In Truth — 2,000
5. What the 1995 Patent Actually Claimed — 2,000

PART TWO — THE PHYSICS OF FORGETTING (10,000 words)

6. The Memory Wall — 2,000
7. Weight as Geography — 2,000
8. Why Quantization Is a Moral Question — 2,000
9. The Bandwidth Budget — 2,000
10. Latency Is a Promise — 2,000

PART THREE — THE SEARCH (10,000 words)

11. Brute Genius and the Exhaustive Method — 2,000
12. The Cartesian Product of Architecture — 2,000
13. Fast Weights, 1991 to Now — 2,000
14. What a Search Server Needs From Its Silicon — 2,000
15. The Limits of Search — 2,000

PART FOUR — THE SILICON MAP (12,000 words)

16. The Cloud Chips — 2,500
17. The Chinese Accelerator Fleet — 2,500
18. ROMA, TOM, and the Return of Solid Weights — 2,500
19. MRAM, RRAM, and the Non-Volatile Turn — 2,500
20. Reading the Spec Sheet Honestly — 2,000

PART FIVE — BUILDING THINKWORKS (12,000 words)

21. The Chassis Brief — 2,000
22. The Passive Backplane — 2,000
23. Daughter Cards: ASR, LLM, ROM, DPU — 2,500
24. The Weight Hierarchy — 2,000
25. The Software Stack — 2,000
26. The Bill of Materials — 1,500

PART SIX — OPERATIONS AND THE LONG NOW (6,000 words)

27. SLOs, Error Budgets, and the Voice Path — 1,500
28. Security by Construction — 1,500
29. The Upgrade Without Replacement — 1,500
30. Afterword: The Appliance That Learned to Think — 1,500

APPENDICES — Glossary, BOM tables, ADR index, patent notes

───
