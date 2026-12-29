# Chapter 13

## Fast Weights, 1991 to Now

We have to go back to 1991, because the idea at the center of this book's search has a birthday and the birthday matters.

In 1991, Jürgen Schmidhuber published a paper with the title "Learning to control fast-weight memories: An alternative to dynamic recurrent networks." It is not a famous paper in the way that "Attention Is All You Need" is famous, but it is one of the most prophetic papers in the history of machine learning. It describes a model in which one network — the "slow" network — generates weights for another network — the "fast" network — and the fast network's weights are updated on every input rather than being fixed after training.

The idea is: instead of training the weights of a recurrent network and then using them as fixed parameters at inference, you train a program that generates the weights, and the generator's output changes the fast network's behavior on every step. The generator is the slow weights (trained by gradient descent), the fast weights are the state (changed by the generator on every step), and the network's behavior is a function of the fast weights at the current moment.

Schmidhuber's framing was that this is an alternative to the standard recurrent architecture. In a standard RNN, the weights are fixed and the state is the thing that changes. In a fast-weight program, the weights themselves are the state — the recurrent state is a matrix of fast weights, and the "recurrence" is the update of that matrix.

This is a strange idea in 1991, and it did not get much traction. The reasons are worth understanding, because they explain why the idea had to wait thirty years to become useful.

Reason one: it was expensive. A fast-weight program has two sets of weights — the slow ones and the fast ones — and the fast ones change on every step. Training the slow weights requires backpropagating through the fast-weight updates, which is expensive. In 1991, it was prohibitively expensive.

Reason two: it was hard to optimize. The fast-weight updates are a kind of inner loop inside the training loop, and gradient descent through inner loops is notoriously difficult. The "meta-learning" literature had to develop techniques like truncated backpropagation through time, second-order methods, and careful initialization before fast-weight programs could be trained reliably. That took until the 2010s.

Reason three: the standard RNN worked well enough. Through the 1990s and 2000s, the standard LSTM/GRU architecture, with its fixed weights and its gated state, was good enough for the problems people cared about. Fast-weight programs were interesting but not necessary. Necessity is the mother of adoption.

So the idea sat. It got occasional mentions in the meta-learning literature — the "learning to learn" line of work — but it was a curiosity. Then two things happened.

Thing one: transformers arrived. In 2017, "Attention Is All You Need" introduced the transformer, and the transformer changed what a "sequence model" could be. The transformer's attention mechanism is a weight-based computation: it computes attention weights from the query-key products and uses those weights to aggregate values. The "attention weights" are, in a real sense, fast weights — they are weights that are computed on the fly from the input and then used to compute the output. The transformer's self-attention is a fast-weight mechanism.

This observation — that attention is a fast-weight program — is not new and it's been made many times, but it's the key to why fast weights became relevant again. The transformer made fast-weight computation mainstream by giving it a form factor that was efficient to train on GPUs.

Thing two: linear attention arrived. The transformer's attention is quadratic in sequence length — the attention matrix is n×n for a sequence of length n — which is expensive for long contexts. A family of linear attention mechanisms was developed that reduces this to linear cost by, essentially, approximating the attention matrix as a product of lower-dimensional matrices. And here's the key: linear attention is exactly a fast-weight program. The state that linear attention maintains is a matrix of fast weights, updated on every token, and the update rule is the attention's write rule.

So the relationship is: linear attention is a special case of the fast-weight program, and the fast-weight program is the general framework of which linear attention is one point. And the 1991 paper is the original statement of the general framework, sitting there waiting for the field to catch up.

This is what makes the fast-weights repository's project interesting. It's not just "let's search architectures." It's "let's go back to the 1991 framework, take it seriously, and enumerate the space of architectures that the framework allows" — a space that was too expensive to enumerate in 1991 and is now cheap enough to enumerate on a modern accelerator fleet.

Now, the axes of the search space — the fast-weight mechanism and the update rule — are exactly the axes that linear attention papers have been exploring separately, without a unifying framework. Each linear attention paper picks a mechanism (a particular way of maintaining the fast-weight state) and a write rule (a particular way of updating it), and shows it works. The papers don't unify; they accumulate. Brute Genius is a tool for unifying — it puts all the combinations in one space and evaluates them on the same scale, so the field can see which mechanisms and which update rules actually matter.

This is a small intellectual revolution, and I want to be careful about claiming too much. Brute Genius doesn't invent the framework; it inherits the framework. Brute Genius doesn't invent the mechanisms; it collects the mechanisms that the literature has proposed. What Brute Genius does is place them in a common space and evaluate them on a common footing. That's not glamorous, and it's not a new idea — it's been done for other spaces — but it's the right thing to do for this space, and the fact that it hasn't been done before is a sign of how much the field has been caught up in its own cleverness.

Laila makes a point here that I think is important. The 1991 paper is not cited by most of the linear attention papers, and that's a failure of the field's memory. The fast-weight program and linear attention are the same idea, and the fact that the field reinvented it in 2020 without citing the 1991 paper is a small scandal of academic history. The fast-weights repository is a kind of reparative project — it's restoring the connection, making the lineage visible, putting the original idea back in the story.

I'm not sure that's the stated purpose of the repository. I'm not sure the authors had the 1991 paper in mind when they started. But the repository's effect is reparative, and the effect is good. The field is stronger when it remembers its own ideas.

There's a practical consequence too, and it's the one that matters for the rest of this book. The fast-weight framework is an architecture. It's not just a theoretical description; it's an implementation — a particular way of organizing a model's computation. The ThinkWorks machine needs to run some architecture. If the architecture is the fast-weight program, then the machine's weight hierarchy has to be designed for the fast-weight program — the slow weights are the base weights that live in ROM, and the fast weights are the per-token state that lives in HBM. That's a natural fit: the fast-weight program's slow weights are exactly the kind of thing that wants to be in ROM (read on every step, never changes during inference), and the fast-weight program's fast weights are exactly the kind of thing that wants to be in HBM (changes on every step, per-token state).

So the connection between Part Three and Part Four is direct: the search finds the architecture, the architecture determines the weight placement, and the weight placement determines the machine. The whole book hangs together because the three parts are not three independent essays; they are three views of the same design decision.

That's what I want the reader to take from this chapter. Fast weights are not a niche. Fast weights are the structure of the modern sequence model, and the framework that makes them explicit is what makes the search possible and the machine coherent.
