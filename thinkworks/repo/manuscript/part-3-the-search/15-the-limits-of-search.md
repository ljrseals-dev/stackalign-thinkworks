# Chapter 15

## The Limits of Search

I want to end Part Three by being honest about what Brute Genius can't do, because a book that only praises its subject is not a book, it's a brochure.

The limits come in three flavors: the limit of the space, the limit of the evaluation, and the limit of the interpretation. Let me take them one at a time.

The limit of the space. Brute Genius enumerates a slice of the space of possible architectures — the slice defined by the fast-weight framework. The slice is small enough to enumerate, which is its virtue. But it is small precisely because it is narrow, and the narrowing is a bet — the bet that the interesting architectures live inside the framework. If the bet is wrong, the search is right and useless: it finds the best architecture inside the slice, and the actually best architecture is outside, and nobody knows.

This is the fundamental limit of any search over a structured space. The space is defined by a framework, and the framework's decisions are prior to the search. The search cannot criticize the framework; it can only explore it. If the framework is wrong, the search will not tell you — it will just give you the best answer within the wrong framework, and you'll be confident because you searched exhaustively.

This is a deep problem, and I don't have a solution. The best I can offer is a discipline: whenever you do an exhaustive search, write down the framework's assumptions and explicitly consider whether they could be wrong. The search doesn't do this for you. The search is only as good as the framework, and the framework is a human artifact that requires human scrutiny.

The limit of the evaluation. Brute Genius evaluates candidates by training them, and training is expensive, so the evaluation is approximate. Early termination, partial training, small-scale proxies — these are all sampling techniques, and they introduce bias. The cell that looks best after 100 steps is not necessarily the cell that is best after 100,000 steps, and the search's report doesn't always make this clear. The search reports what it measured; it cannot report what it would have measured if it had trained longer.

This is a limit of all empirical search. You can always train longer, evaluate more carefully, run more seeds. The question is where to stop. Brute Genius stops at a budget, and the budget is a choice, and the choice is not neutral — it biases the search toward architectures that are fast to show promise rather than architectures that are best in the long run. The tool should be honest about this (and from what I can tell, it is), but honesty about the bias doesn't remove the bias.

The limit of the interpretation. The search produces a Pareto frontier, and the frontier is data. But the frontier is not knowledge until a human interprets it. Why is cell A better than cell B? Which axis is doing the work? Which part of the architecture is load-bearing and which is incidental? The search cannot answer these questions, because it only scores the cells; it doesn't explain the scores. The explanation is a separate act, done by a human, using the search's report as evidence.

This is the limit that's most often forgotten. A search produces numbers; understanding is a separate activity. The fast-weights repository's report is evidence, not conclusion. The conclusion requires someone to read the report and think, and that someone is a human, and the human's thinking is where the insight lives.

Laila's version of this: the search is a microscope, not a scientist. A microscope makes small things visible; it does not interpret what it makes visible. The interpretation is the scientist's job. Brute Genius is a microscope for the fast-weight architecture space, and the scientist is whoever reads its report and draws the conclusion.

Now, there's a fourth limit, and it's the one that connects Part Three back to Part Five, and it's the one I want to end on because it's the most important for the book's thesis.

The limit of transfer. The search finds an architecture in simulation, on a search server, with a particular training setup, particular hyperparameters, particular datasets. The architecture has to transfer to a different machine — the inference machine — with a different workload — the voice path — with a different budget — 300 milliseconds end-to-end. And transfer is not guaranteed. The best architecture in the search is not necessarily the best architecture in the inference machine, because the two machines have different bottlenecks.

This is the most important limit, and it's the reason the book has a Part Four and a Part Five. The search finds candidate architectures. The machine has to host one of them. The hosting is not automatic — it requires the architecture to be deployed on the machine's weight hierarchy, and the weight hierarchy was designed before the architecture was known. There is a chicken-and-egg problem: the machine is designed for the architecture, and the architecture is searched on the machine, and neither is prior to the other.

The resolution, in practice, is iteration: design a machine, search for architectures that fit the machine, refine the machine for the architectures that the search finds, search again. This is co-design, and it's the actual process of building a machine. It's not a sequence of independent decisions; it's a loop of interdependent ones. Brute Genius is a tool in the loop, not the answer to the loop.

So the honest summary of Part Three is: the search is a powerful tool for exploring a well-defined space, and it is a limited tool because the space is defined by a framework that the search cannot criticize, the evaluation is approximate by necessity, the interpretation requires a human, and the transfer to the deployment machine requires co-design. The search informs the machine; it does not determine it.

That's what I want the reader to take from Part Three. The search is not the answer. The search is part of the answer. The whole answer requires the search, the machine, and the co-design between them.

And that's exactly what Part Four is about. The search found the architectures; the architectures have requirements on the silicon; the silicon comes in a variety of forms — cloud GPUs, Chinese accelerators, ROMA/TOM weight-storage chips, eMRAM and RRAM non-volatile technologies. Part Four is the silicon map: what's out there, what each technology is good at, and how to choose among them for the ThinkWorks machine.
