# Presentation script (≈11 minutes) — speak naturally, do not read word for word

*Adapt the bracketed parts to your real final numbers. Split the slides between all group members (everyone must speak).*

**Slide 1 (20 s).** Good morning. We present Project 4: a ReAct agent that does web research with tools.

**Slide 2 (60 s).** A language model has a problem: it only knows what it saw during training, so it can be out of date, it can
make up facts, and it is not reliable with calculations. The idea of an agent is simple: we give the model tools, and the model decides
when to use them. Our goal was a small agent that runs locally, with no paid API, and an honest evaluation against the same model without tools.

**Slide 3 (60 s).** The method is called ReAct. The model repeats three things. First a Thought: what do I need? Then an Action:
I call a tool. Then an Observation: I read the result. It loops until it can write a Final Answer. The reasoning chooses the action, and the result
of the action corrects the reasoning.

**Slide 4 (60 s).** Here is our architecture. The important point is the split of work: the model only decides, and Python runs the tool
and returns the result. We also use a stop word, "Observation:", so the model cannot invent a tool result by itself.

**Slide 5 (60 s).** We have three tools. Search uses DuckDuckGo and returns the top three results. Read downloads a page and keeps 3,000
characters. Calc is a safe calculator built with the `ast` module — we never use `eval`, so it cannot run code.

**Slide 6 (45 s).** For robustness, the agent stops after eight steps, uses temperature zero, blocks the same action twice, and answers format errors with
a reminder. A tool error becomes an observation instead of a crash. Every run is saved as a JSON trace, and anything that looks like an API key is hidden.

**Slide 7 (90 s).** [Live demo or screenshot.] We ask: "Compute 17 percent of 2350". The model thinks it needs arithmetic, calls calc,
gets 399.5, and answers. You can see each step, and the same steps are saved in the trace file.

**Slide 8 (60 s).** For the evaluation we have a baseline: the same Llama 3 without tools. We measure four things: success rate checked by hand,
average steps, tool accuracy, and a human score for the reasoning from one to five. We ran 10 factual questions, and we prepared a 30-question set — ten factual, ten comparative, ten multi-hop —
[say here whether you have run it].

**Slide 9 (75 s).** On the ten questions, the plain model got 6 correct and the agent got 7, with an average of 4.6 steps and every
expected tool used. But we want to be honest: this is one question of difference on an easy set, so we cannot say the agent is better. The baseline
even answered "I don't know" four times, which is safe but not useful; the agent solved three of those.

**Slide 10 (75 s).** Three failures. One: asked for the highest mountain in Africa, the agent gave the height of Kilimanjaro, so it answered a nearby question.
Two: for the first president of Algeria and the symbol of gold, it said it could not find enough evidence, even though the plain model knew gold.
So tools can hurt when retrieval is weak. We also saw unnecessary calculator calls, a leaked phrase in one answer, and no sources.
We fixed these in the code and we will measure the effect in the next run.

**Slide 11 (45 s).** Limitations: a small, mostly easy test set; manual scoring is subjective; a local 8B model sometimes breaks the format;
and our protection against prompt injection is designed but not yet tested with a hostile web page.

**Slide 12 (45 s).** To conclude: we built a working local ReAct agent with traces and a full evaluation pipeline. On easy questions tools did not clearly beat
the baseline, so the harder 30-question set is the real test. Next steps: run it, compare a second model, test injection, and let the agent read a second result before giving up.
Thank you — we are ready for your questions.

## Likely questions — short answers
- *Why not just use a bigger model?* Tools give fresh facts and exact arithmetic that weights cannot guarantee.
- *Why max 8 steps?* To bound cost and stop loops; the course specification also asks for it.
- *Is the agent better than the baseline?* Not proven on 10 easy questions (7 vs 6); the 30-question run answers this.
- *How do you handle prompt injection?* Pages are labelled untrusted, the prompt forbids following them, `read` warns, calc cannot run code, steps are limited; a hostile-page test is still to do.
