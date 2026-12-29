# Chapter 12

## The Cartesian Product of Architecture

I want to walk through the search space explicitly, because the interesting thing about it is not the size, it's the shape.

Picture a grid. On the horizontal axis, the fast-weight mechanism. Let's say there are six distinct mechanisms in the framework. On the vertical axis, the update rule. Let's say there are four distinct update rules — combinations of write policy and erase policy. The grid has twenty-four cells. Each cell is a complete architectural specification: mechanism M with update rule R. Each cell is runnable — you can build it, train it, score it.

Twenty-four cells is not a large search. You could enumerate it on a laptop if the training were cheap. The interesting thing is not the enumeration; it's the landscape.

Here's what the landscape typically looks like. Some cells are dead — the combination is unstable or the model doesn't learn at all. Some cells are mediocre — the model learns but poorly. Some cells are good — the model learns, generalizes, and is cheap. And some cells are surprising — the combination that nobody would have tried if they'd reasoned about it, and it turns out to be the best one.

The surprising cells are the point of the exhaustive method. If you reason about the space, you skip the surprising cells, because they don't look promising. You pick the cell that looks best from first principles, and you miss the cell that actually is best. The exhaustive method doesn't skip. It evaluates every cell, including the ones that look bad, and sometimes the ones that look bad are the ones that work.

This is not a hypothetical. The history of architecture search is full of surprises. The combination that works is often the one that violates some heuristic. The reason heuristics exist is that they're usually right; the reason exhaustive search exists is that "usually" is not "always."

Now, the grid is not a grid. That's the thing.

The two axes — mechanism and update rule — are not independent in practice. Some update rules only make sense for certain mechanisms. A gated update rule, for instance, presupposes a mechanism that has a notion of a gate. If you try to combine a gated update rule with a mechanism that has no gate, you get a cell that is either degenerate or a compile error. The Cartesian product includes those cells, and the search has to handle them: some cells are invalid, and the invalid cells need to be marked, not skipped.

This is what a structured search space looks like. It's a Cartesian product in the specification, but it's a subset of the Cartesian product in the realizable space. The search has to know which cells are realizable and which are not, and the knowledge of realizability is part of the framework, not part of the search.

So the search space is really: the Cartesian product of the axes, intersected with the set of realizable combinations. The intersection is where the interesting architecture lives. The parts of the grid that are "cut out" tell you something — they tell you which combinations of mechanism and update rule the framework cannot support, and that tells you something about the framework.

Laila's version of this: the framework is a bias, and the bias is what makes the space tractable. A framework that could support every combination would have a space too large to enumerate. A framework that supports only a few is a framework that has made a lot of decisions for you. The interesting design question is: what decisions should the framework make, and what should it leave open? The fast-weights framework has made a bet — it leaves the mechanism and the update rule open and fixes everything else. That bet is what makes the enumeration possible.

Now, the scoring. How does a cell get evaluated?

A cell is a complete architecture. To evaluate it, you have to train it. Training a transformer is not cheap — a small one is minutes, a large one is days. So the search has to allocate a compute budget to each cell. This is where the engineering of the search tool matters. A naive exhaustive search trains every cell to completion, which is wasteful because most cells are bad and you know they're bad after a few steps. A smarter exhaustive search uses early termination — it trains every cell for a short time, sees which ones are promising, and only trains those to completion.

But notice: early termination is a sampling technique, not an exhaustive one. It's a way of approximating the exhaustive search when the exhaustive search is too expensive. So even an "exhaustive" search is usually not fully exhaustive in the strict sense. It's exhaustive in the specification — every cell is considered — and approximate in the evaluation — not every cell is fully trained.

This is an important honesty point. When people say "we searched the whole space," they usually mean "we considered every point in the space and evaluated every point approximately." They rarely mean "we trained every point to convergence." The distinction matters because the landscape is approximate — the cell that looks best after 100 steps is not necessarily the cell that is best after 100,000 steps. The early-termination approximation introduces its own bias.

Brute Genius, as far as I can tell, is honest about this. It reports the search budget per cell. It reports which cells were fully trained and which were early-terminated. It doesn't claim to have done the impossible; it claims to have done the possible and to have documented the gap.

The objectives are the other thing. An evaluation is not just "validation loss." It's a vector of metrics, and the search has to produce a Pareto frontier rather than a single winner. Because there is no single winner. The cell with the lowest loss might be the slowest to train. The cell with the best memory footprint might have the worst loss. The cell with the best throughput might not converge at all. The Pareto frontier is the set of cells where no other cell is better on every metric. The user picks their point on the frontier, and the choice depends on their constraints.

This is what it means to say the search is declarative: the user declares what they care about, and the search returns the frontier. The search does not make the decision. It informs the decision. The distinction is the difference between a recommender and a decision-maker, and it's the difference between a research tool and a product.

There's a deeper point here, and it's the one that connects this chapter to the next.

The search space of fast-weight architectures is small because the framework has been narrowed. But the space of all possible architectures is enormous — infinite, arguably. So the exhaustive search is a search over a slice of the space, and the slice is defined by the framework's commitments. If the framework is wrong — if the interesting architecture lives outside the slice — then the exhaustive search will find the best architecture within the slice and miss the actually best architecture outside it.

This is the fundamental limit of any search, and it's the subject of Chapter 15. For now, the point is: the exhaustive method is only as good as the space it's enumerating. And the space it's enumerating is only as good as the framework that defines it. So the design of the framework is the real intellectual work; the enumeration of the space is the engineering work; and the scoring of the cells is the infrastructure work.

Brute Genius does the engineering and infrastructure work. The framework designers do the intellectual work. Both are necessary, and the tool is honest about which one it is.
