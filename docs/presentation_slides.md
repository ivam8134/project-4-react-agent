# Presentation — ReAct Agent with Tools for Web Research (≈11 min, 12 slides)

> Numbers shown are from the real 10-question run. Anything marked **pending** must be replaced by the group's own
> 30-question results (or left as "pending") before the defense.

---

## Slide 1 — Title
ReAct Agent with Tools for Web Research · Project 4 · Group <names> · Prof. A. Moussaoui

## Slide 2 — Problem and motivation
- An LLM's knowledge stops at training time; it cannot check facts or compute reliably.
- Idea: give it tools (search, read, calc) and let it reason about when to use them.
- Goal: a small, local, understandable agent — and an honest evaluation against a plain LLM.

## Slide 3 — What is ReAct?
Thought → Action (tool) → Observation → … → Final Answer (Yao et al., 2022). Reasoning guides actions; observations correct reasoning.

## Slide 4 — Architecture
Diagram from `docs/architecture.md`: LLM decides, Python executes the tool, the observation returns to the LLM. Stop word `Observation:`.

## Slide 5 — The three tools
| Tool | What it does | Safety |
|---|---|---|
| search | DuckDuckGo, top 3 results | retry, error as observation |
| read | page text, 3,000 chars | only http(s), untrusted-data label, injection warning |
| calc | arithmetic | `ast`, never `eval` |

## Slide 6 — Guardrails
Max 8 steps · temperature 0 · repeated action blocked · bad format reminder · tool errors never crash the agent · JSON/JSONL traces · keys redacted.

## Slide 7 — Example trace
Live or screenshot: `python main.py "Compute 17% of 2350."` → Thought, `calc("0.17*2350")`, Observation 399.5, Final Answer. (Use a real trace from `logs/`.)

## Slide 8 — Dataset and evaluation method
- Done: 10 factual questions. Pending: 30 questions (10 factual / 10 comparative / 10 multi-hop).
- Metrics: success rate (manual), average steps, tool accuracy, human reasoning score (1–5).
- Baseline: same Llama 3, no tools.

## Slide 9 — Results (10 questions, Llama 3)
| | Success | Avg steps | Tool acc. | Human |
|---|---|---|---|---|
| Plain LLM | 0.60 | – | – | 3.8 |
| ReAct agent | 0.70 | 4.6 | 1.00 | 3.6 |
Chart: `results/comparison_10.png`. Honest reading: 1 question difference, set too easy. 30-question results: **pending**.

## Slide 10 — Failure analysis
- Answered a nearby question (Kilimanjaro's height).
- Two abstentions on easy facts (first president of Algeria, symbol of gold) — the baseline knew gold.
- Unnecessary `calc` calls, leaked "I now know the final answer.", no sources → fixed in code, re-run pending.

## Slide 11 — Limitations and safety
Small mostly-easy test set · subjective manual scoring · 8B local model · DuckDuckGo rate limits · injection protections designed but not yet tested with a hostile page.

## Slide 12 — Conclusion and next steps
Working local ReAct agent with traces and an evaluation pipeline. Tools did not clearly beat the baseline on easy questions — the harder 30-question set will show where they help. Next: 30 questions, second model, injection test, read-a-second-result fallback. Questions?
