---
title: "ReAct Agent with Tools for Web Research"
subtitle: "LLM module — Project 4 — Ferhat Abbas University Sétif 1, 2026–2027"
author: "Group: <FILL IN names and student IDs> — Prof. A. Moussaoui"
date: "December 2026"
---

> **Status of experiments.** Completed: the 10-question evaluation (agent and baseline, Llama 3, manually reviewed) and
> 20 offline unit tests. **Pending** (needs Ollama and internet on the group's machine): the 30-question evaluation, a
> second-model comparison (GPT-4o-mini or another local model), and a re-run of the 10 questions with the latest code fixes.
> No number below is estimated; pending cells are marked *pending*.

## 1. Introduction

A language model alone cannot access the web: its knowledge stops at training time and it cannot verify facts.
An *agent* adds tools. This project builds a small agent that answers factual questions by searching the web, reading
pages and calculating, and that shows its reasoning step by step. The objectives, from the course specification (Project 4),
are: a ReAct loop (Thought → Action → Observation), three tools (search, read, calc), a CLI, evaluation against a plain
LLM baseline, and an analysis of failures. Everything runs locally (Ollama, Llama 3); no paid API is required.

## 2. Background and related work

- **ReAct** (Yao et al., 2022, arXiv:2210.03629) interleaves reasoning and acting: the model writes a thought, calls a tool,
  reads the observation and repeats until it can answer.
- **Tool-augmented LLMs** such as Toolformer, and frameworks such as LangChain agents or AutoGPT, follow the same idea with
  more machinery. Retrieval-augmented generation (Lewis et al., 2020) grounds answers in retrieved text.
- **Risks**: bad search results, infinite loops, and *prompt injection* — instructions hidden in web pages (the course booklet
  lists these as the main robustness challenges).

## 3. ReAct architecture

```
User question
   |
   v
 LLM (Llama 3, temperature 0)  <-----------------------+
   |  writes  Thought + Action: tool("arg")              |
   v                                                     |
 Python parser (agent.parse_output)                      |
   |-- Final Answer ---------------------> stop          |
   |-- invalid format / unknown tool -> error observation+
   v                                                     |
 Tool execution: search | read | calc                    |
   v                                                     |
 Observation (text) -> appended to the conversation -----+
```

The LLM only *decides*; Python *executes* the tool. The stop sequence `Observation:` prevents the model from inventing tool results.

## 4. System methodology

| Parameter | Value | Reason |
|---|---|---|
| Max steps | 8 | prevents infinite loops |
| Search results | top 3 | fits in context |
| Page length | 3,000 characters | context limit |
| Temperature | 0 | deterministic reasoning |

Protections: invalid output gets a format reminder; unknown tools return an error observation; an identical repeated action
is blocked; tool exceptions become observations (the agent never crashes); the run stops at `max_steps` with an explicit status.
Each run returns `answer, status, steps, tools_used, sources, trace` and is saved as JSON (`logs/`) and as one JSONL line
(`results/agent_traces_<tag>.jsonl`) with every step: thought, action, tool input, observation, final answer, sources.
Strings that look like API keys are redacted before saving.

## 5. Tools and implementation

- **search(query)** — `ddgs` (DuckDuckGo, no key), 2 attempts, returns title/URL/snippet of the top 3 results.
- **read(url)** — `requests` + BeautifulSoup, removes scripts/nav/footer, truncates to 3,000 characters, only http(s), timeouts,
  and a warning if the text looks like an injection attempt.
- **calc(expression)** — safe evaluator built on `ast` (numbers and `+ - * / // % **` only, exponent limit); never `eval`.
- **Baseline** — the same model answers in one sentence with no tool. **LLM layer** (`llm.py`) — Ollama by default; an optional
  OpenAI branch exists for `gpt-*` models but is **untested** (no API key was available).

Source attribution: the agent records the pages it read first, then the search-result URLs, in the `sources` field.

## 6. Experimental setup

- **10-question set** (`data/test_questions_10.csv`): all factual, mostly easy. Used for the completed run.
- **30-question set** (`data/test_questions_30.csv`): 10 factual, 10 comparative, 10 multi-hop (columns: question,
  expected_answer, type, expected_tool, source). Answers were chosen to be stable and checkable on Wikipedia/arXiv; **they must be
  re-verified by the group before the final run**. Four questions require `calc` (1 factual, 1 comparative, 2 multi-hop).
- **Procedure**: `evaluate.py` runs every question (a failing question is recorded, not fatal), then a human fills
  `manual_correct` and `human_score` after checking the answer against the source. `compare.py` builds the comparison table and chart.

## 7. Evaluation metrics

1. **Success rate** = manually correct answers / questions (`auto_match` is only a hint with false positives).
2. **Average steps** per question (agent only).
3. **Tool accuracy** = questions where every expected tool was used / questions.
4. **Human reasoning score** (1–5), rated by hand from the trace.

## 8. Results

### 8.1 Completed — 10 factual questions (Llama 3, manual review; run before the latest fixes)

| System | Success | Avg steps | Tool accuracy | Human (1–5) |
|---|---|---|---|---|
| Plain LLM | 6/10 = 0.60 | n/a | n/a | 3.8 |
| ReAct agent | 7/10 = 0.70 | 4.6 | 1.00 | 3.6 |

Figure: `results/comparison_10.png`. The agent answered 3 questions that the baseline abstained on and lost 2 that the baseline
knew. The difference is **one question out of ten**, which is not statistically meaningful, and the set is too easy to
separate the two systems.

### 8.2 Pending — 30 questions (by type)

| System | Factual | Comparative | Multi-hop | Overall |
|---|---|---|---|---|
| Plain LLM | *pending* | *pending* | *pending* | *pending* |
| ReAct agent | *pending* | *pending* | *pending* | *pending* |

## 9. Model comparison

Llama 3 versus a second model (GPT-4o-mini, as in the course booklet, or a local model such as Mistral via `--model mistral`) is
**pending**. The code supports it (`python evaluate.py --mode agent --model <name>`); the OpenAI path needs `OPENAI_API_KEY`
and the `openai` package and has not been run.

## 10. Error analysis

Full details in `docs/error_analysis.md`. On the 10-question run the three agent failures were: answering a nearby question
(height of Kilimanjaro instead of "highest mountain in Africa"), and two abstentions ("could not find enough evidence") on easy
facts. Quality problems on correct answers: a leaked "I now know the final answer." (fixed in code), unnecessary `calc` calls
(prompt rule added), and missing source citations (sources are now recorded). Root causes are **hypotheses** until the saved
traces are inspected.

## 11. Safety and prompt injection

Web pages are untrusted data: the system prompt says so (rule 4), `read` labels text as untrusted and adds a warning when it finds
phrases such as "ignore previous instructions", `calc` cannot execute code, and the step limit bounds any hijacked loop.
A dedicated injection test page has **not** been built or run yet; the protections above are therefore *designed but not
experimentally validated*.

## 12. Limitations

Small and mostly easy test sets; manual correctness and human scores are subjective; a local 8B model may misformat actions;
DuckDuckGo may rate-limit; only the first 3,000 characters of a page are read; the baseline prompt makes the model abstain,
which affects the comparison; the code was unit-tested with a fake LLM, and the real-model behaviour is known only from the 10-question run.

## 13. Conclusion and future work

The project delivers a working, locally runnable ReAct agent with three tools, safety limits, JSON/JSONL traces, a baseline and an
evaluation pipeline. On 10 easy questions the agent is on par with a plain LLM (0.70 vs 0.60); the harder 30-question set is
needed to show where tools help. Future work: run the 30 questions, add a second model, an injection test, retrieval fallback
(read a second result before abstaining), and optionally memory, multi-agent planning, MCP or a HuggingFace Space.

## 14. References

1. S. Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models*, ICLR 2023 (arXiv:2210.03629).
2. A. Vaswani et al., *Attention Is All You Need*, NeurIPS 2017 (arXiv:1706.03762).
3. P. Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, NeurIPS 2020.
4. T. Brown et al., *Language Models are Few-Shot Learners*, NeurIPS 2020.
5. L. Ouyang et al., *Training Language Models to Follow Instructions with Human Feedback*, NeurIPS 2022.
6. H. Touvron et al., *Llama 2: Open Foundation and Fine-Tuned Chat Models*, arXiv:2307.09288, 2023.
7. E. J. Hu et al., *LoRA: Low-Rank Adaptation of Large Language Models*, ICLR 2022.
8. Ollama — https://ollama.com ; `ddgs` package; BeautifulSoup — https://www.crummy.com/software/BeautifulSoup/
9. LangChain agents documentation — https://python.langchain.com/docs/modules/agents/
10. Model Context Protocol — https://modelcontextprotocol.io

*Tools used:* an AI assistant (Claude) helped to write code, tests and this report, as declared under section 3.9 of the regulations.
