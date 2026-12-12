# Error analysis

**Scope.** This analysis uses only the real, manually reviewed 10-question run
(`results/results_agent.csv`, `results/results_baseline.csv`), produced on the group's machine with
Llama 3 (Ollama) *before* the latest code fixes. The per-question JSON traces of that run are not in the
repository (`logs/` is git-ignored), so the **"why"** columns are hypotheses to confirm by opening the
traces, not proven causes. The 30-question run is **pending** (see section 4).

## 1. Summary of the 10-question run (real numbers)

| System | Success (manual) | Avg steps | Tool accuracy | Human score (1-5) |
|---|---|---|---|---|
| Plain LLM (no tools) | 6/10 = 0.60 | n/a | n/a | 3.8 |
| ReAct agent | 7/10 = 0.70 | 4.6 | 10/10 = 1.00 | 3.6 |

The gap is one question; with n = 10 it is **not** statistically meaningful. The agent fixed 3 questions the baseline
abstained on (ReAct arXiv year, wilaya number, 17% of 2350) but lost 2 that the baseline answered from its own
knowledge (highest mountain in Africa, symbol of gold).

## 2. Agent failures (wrong answers)

| # | Question | Category | What happened | Why (hypothesis) | Impact | Improvement |
|---|---|---|---|---|---|---|
| A1 | Highest mountain in Africa | Reasoning mistake / incorrect final answer | Answered with Kilimanjaro's *height* (5,895 m), never stating it is the highest mountain in Africa. `auto_match` gave a false positive. Also used `calc` for no reason (5 steps). | The model answered a nearby question from the page it read; no check that the answer matches the question. | Wrong answer (score 2). | Add "Check that your final answer directly answers the question" to the prompt; reviewer must not rely on `auto_match`. |
| A2 | First president of Algeria | Incorrect search results / over-cautious abstention | Searched and read a page (4 steps), then said "I could not find enough evidence". | Top-3 snippets or the first 3,000 characters of the page may not contain the name; rule 5 pushes the model to abstain. | Wrong answer (score 1); baseline also failed (abstained). | Read a second result before giving up; try a reformulated query (suggested in prompt). |
| A3 | Chemical symbol of gold | Retrieval/parsing failure | Gave up after 5 steps with only `search` calls, on a trivial fact the baseline knew. | Search snippets probably did not contain "Au" explicitly; no `read` was tried. | Agent worse than baseline; shows tools can hurt when retrieval is weak. | Force one `read` before abstaining; allow the model to use its own knowledge when evidence is absent but clearly labelled. |

## 3. Quality problems on correct answers

| # | Category | Observed | Status |
|---|---|---|---|
| Q1 | Format leak | Berlin Wall answer contained "I now know the final answer." (model wrote `Final Answer:` twice) | **Fixed in code** (`parse_output` takes the last `Final Answer:` and `clean_answer` removes the leftover; unit-tested). Not re-run on the real model. |
| Q2 | Unnecessary steps / wrong tool | `calc` called on non-arithmetic questions (highest mountain, "Attention" author, wilaya number); `calc` twice on the arithmetic question; a repeated search. | **Mitigated**: prompt rule 1 now says calc is only for arithmetic; repeated identical actions were already blocked. Effect to be measured in the next run. |
| Q3 | Missing citations | The final answers contain no source URL; the old CSV had no sources column. | **Fixed in code**: every run now records `sources` (pages read, then search results) in the CSV and JSONL traces. Not re-run on the real model. |
| Q4 | Baseline abstentions | Plain LLM answered "I don't know" 4 times (no hallucination, but no answer). | Not an error to fix; evidence that the baseline prompt is conservative. |

## 4. Framework for the 30-question run (pending)

After running `python evaluate.py --mode agent --csv data/test_questions_30.csv` and reviewing the CSV, classify each
wrong or low-score row with these categories, and fill the table from the real traces in
`results/agent_traces_30.jsonl` (do not invent examples):

`bad search results` · `poor tool selection` · `bad page extraction` · `reasoning mistake` · `wrong final answer` ·
`unnecessary steps` · `missing citation` · `tool error` · `max steps reached`

| Question | Type | Category | What happened | Why | Impact | Improvement |
|---|---|---|---|---|---|---|
| (to fill) | | | | | | |

Categories where multi-hop questions are expected to be hardest (hypothesis to test, not a result): losing the
first hop's answer when forming the second query, and exceeding 8 steps.
