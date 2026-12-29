# Chapter 2

## A Short History of the Telephone Call

To understand why the 1995 machine was built the way it was, you have to understand the telephone call, because the telephone call is the single most demanding real-time workload that ordinary computing has ever been asked to serve.

A telephone call is not data. Data can be late. Data can be retried, buffered, reordered, resent. A file transfer that stalls for two seconds and then resumes is a file transfer that worked. A telephone call that stalls for two seconds is a silence, and silence is not neutral. Silence in a phone call is a message: it means the other person has stopped listening, or the line has died, or something worse. Human beings are exquisitely tuned to the rhythm of conversation. The ear forgives a hiss, a crackle, a bad connection — and it does not forgive a gap where a syllable should have been.

This is why telephony developed time-division multiplexing long before computer networking had anything like it. TDM is a scheduling discipline dressed up as a wire protocol. The line is divided into frames. Each frame is divided into slots. Each slot belongs to a channel — a call — and the channel gets its slot on a strict schedule, whether or not it has anything to say. An empty slot is wasted on purpose. That waste is the price of the promise: the promise that when the slot comes around again, it will be there, and the call will not have been overtaken by some chatty neighbor.

Read that again and then read the 1995 patent. The machine is built out of TDM slots. Its whole architecture is a bet that speech recognition can be done inside the slot budget. That is the real constraint, not the CPU speed, not the memory size. The 486 is whatever it is; the question is whether the recognizer finishes before the next frame arrives.

Now here is the thing that modern AI has forgotten, and this is the pivot of the entire book: a language model serving a voice request is a TDM problem with extra steps. The audio arrives on a schedule. The speech recognition must finish on a schedule. The language model must begin generating tokens on a schedule. The text-to-speech must begin speaking on a schedule. The response must go back to the caller on a schedule. Every stage is a slot, and the slots are chained, and if any slot is missed the user hears silence — or worse, hears a system that "thinks" for four seconds and then says "Sorry, I didn't catch that."

We have built the most capable language models in human history and we have placed them at the end of a pipeline that has no idea it is a telephone call. We serve them over HTTP. HTTP is a beautiful protocol for documents. It is a terrible protocol for conversation. HTTP says: send a request, wait, get a response. It has no notion of a slot. It has no notion of a deadline. It has no notion of the difference between late and wrong, which is the only distinction that matters in telephony.

The 1995 machine would have been bewildered by HTTP. Not because its engineers were unsophisticated — they were not; the speech-recognition daughter cards of that era were works of real engineering — but because their whole world was organized around when things had to happen, and HTTP organizes around whether things eventually happened. These are different philosophies, and they produce different machines.

Let us be concrete about the numbers, because the numbers are where this argument gets its teeth.

Human conversational turn-taking has a rhythm. The gap between one speaker finishing and the other starting is typically a few hundred milliseconds. In a face-to-face conversation, people manage this with an astonishing set of cues — intonation, eye contact, breath — and it works out to something like two hundred to three hundred milliseconds of typical gap, with a great deal of variation. On the telephone, the cues are thinner but the tolerance is roughly the same. A system that takes more than about a second to begin responding has already broken the rhythm. A system that takes three seconds has left the conversation. It may come back and say something brilliant, but it will have said it to someone who has already decided the system is slow.

So here is the budget. From the moment the caller stops speaking, you have on the order of a few hundred milliseconds before the response should begin. In that budget you must do: end-of-speech detection, speech recognition of the final words, language model prefill of the recognized text, and the first token of generation. (You can hide some of the recognition and prefill by streaming — recognizing while the caller is still speaking, prefilling the partial transcript, using speculative techniques — and you should. But you cannot hide all of it. The last words are the last words.)

Now ask: how many servers, how many cards, how many copies of the model does that require? And the answer the industry has converged on is a lot, because the model is big and the budget is small and the memory is far away.

This is the point at which someone usually says: "Well, but that's just a latency engineering problem. You add a speculative decoder, you cache the KV, you pin the weights, you colocate. Modern serving stacks do this." And they are right — modern serving stacks do this, and they do it well, and this book is not a criticism of them. This book is a criticism of the hardware they are forced to do it on.

Because here is the thing about pinning weights: you can only pin what fits. If your model is eighty gigabytes and your accelerator has eighty gigabytes of high-bandwidth memory, you can just barely pin it, and then you have no room for the KV cache, no room for activations, no room for the second model, no room for the tenant next door. So you shard the model across cards, and now every token crosses a fabric, and the fabric has latency, and the latency is not deterministic because fabrics are not telephony. They are packet networks wearing a costume. They promise delivery. They do not promise when.

The 1995 machine did not have this problem. It did not have this problem because its model — the speech recognizer — was small enough to live on the daughter card, and the daughter card had its own local memory, and the bus to the host was used for control and not for the hot path. The model was close. Not because the engineers were cleverer than us, but because they had accepted a constraint we have decided to pretend does not exist.

The constraint is this: the thing that thinks has to be near the thing that speaks. Not near in the sense of "in the same data center." Near in the sense of "on the same board, or better, in the same package." Every hop you add between thought and speech is a delay you cannot get back, and the delay is not even the worst of it — the worst of it is that the delay is variable, and variable delay is what destroys the rhythm of a conversation.

The TDM slots of 1995 were a promise. We need the promise back. We need a machine whose architecture says, in its bones: the thought will arrive in its slot.

That machine is ThinkWorks. But before we can specify it, we have to understand the next piece of the 1995 design: the bus.
