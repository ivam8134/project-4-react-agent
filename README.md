# Project 4 — ReAct Agent with Tools for Web Research

LLM module, Ferhat Abbas University Sétif 1 — Prof. A. Moussaoui.
Group members: <FILL IN: names + student IDs>

A local agent (Ollama + Llama 3) that answers questions by looping
**Thought -> Action -> Observation** until it gives a **Final Answer** (max 8 steps).
Tools: `search` (DuckDuckGo via `ddgs`), `read` (web page text, 3000 chars), `calc` (safe calculator).
No paid API is required.

## Architecture
```
question -> LLM (decides) -> parser -> tool (search | read | calc) -> Observation -> back to LLM ... -> Final Answer
```
The LLM only decides; Python runs the tool. Details: `docs/architecture.md`.

## Features
- ReAct loop, max 8 steps, temperature 0, top-3 search results, 3,000 characters per page
- Format-error reminder, unknown-tool handling, repeated-action blocking, tool errors never crash the agent
- Source tracking (`sources`: pages read, then search-result URLs)
- JSON trace per run (`logs/`) and one JSONL file per evaluation (`results/agent_traces_<tag>.jsonl`); key-like strings are redacted
- Baseline (plain LLM), evaluation script, comparison script with chart
- Optional OpenAI backend for `gpt-*` models (**untested**, needs `OPENAI_API_KEY` in your shell)

## Requirements and installation
Python 3.10+, [Ollama](https://ollama.com), internet access for search.
```
python -m venv venv
venv\Scripts\activate          # Windows   (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
ollama pull llama3             # ~4.7 GB, once
ollama serve                   # only if Ollama is not already running
```

## Run
```
python main.py "What is the capital city of Australia?"
python main.py                 # interactive mode
python main.py "..." --model mistral --max-steps 8
```

## Evaluate
```
python evaluate.py --mode agent    --csv data/test_questions_30.csv
python evaluate.py --mode baseline --csv data/test_questions_30.csv
# open results/results_<mode>_30.csv, check each answer against the "source" column,
# fill manual_correct (yes/no) and human_score (1-5), then:
python evaluate.py --mode agent    --csv data/test_questions_30.csv --summary
python evaluate.py --mode baseline --csv data/test_questions_30.csv --summary
python compare.py --agent results/results_agent_30.csv --baseline results/results_baseline_30.csv --out results/comparison_30
```
Another model: add `--model mistral` (files get the suffix `_mistral`). Old result files are never overwritten.

## Tests (no internet / no Ollama needed)
```
python -m pytest -q          # 20 tests; saved output: results/test_report.txt
```

## Dataset
- `data/test_questions_10.csv`: 10 factual questions (original set, already evaluated).
- `data/test_questions_30.csv`: 10 factual + 10 comparative + 10 multi-hop; columns
  `question, expected_answer, type, expected_tool, source`. Re-check every expected answer before the final run.

## Results
Real, manually reviewed, 10 questions, Llama 3 (run before the latest code fixes):

| System | Success | Avg steps | Tool accuracy | Human (1-5) |
|---|---|---|---|---|
| Plain LLM | 0.60 | - | - | 3.8 |
| ReAct agent | 0.70 | 4.6 | 1.00 | 3.6 |

One question of difference on an easy set: not statistically meaningful. 30-question results and the second-model
comparison are **pending**. See `docs/error_analysis.md` and `docs/final_report.md`.

## Project structure
```
agent.py  main.py  tools.py  prompts.py  llm.py  baseline.py  evaluate.py  compare.py
data/     test_questions_10.csv  test_questions_30.csv
results/  historical 10-question CSVs, comparison_10.*, evaluation_summary_*_10.json, test_report.txt
docs/     architecture, demo_guide, progress_report, error_analysis, final_report, presentation_slides, presentation_script
tests/    test_agent.py  test_tools.py  test_evaluate.py
```

## Safety
Web pages are untrusted data: the system prompt forbids following them, and `read` adds a warning when a page
contains instruction-like text. `calc` uses `ast` (never `eval`). A hostile-page test has not been run yet.

## Limitations
Small, mostly easy test sets; manual scoring is subjective; local 8B model may misformat actions; DuckDuckGo may
rate-limit; only the first 3,000 characters of a page are read; real-model behaviour of the latest fixes is not yet measured.

## Tools used
<FILL IN: declare the AI assistant used (Claude helped write code, tests and documents), as required by regulations section 3.9.>
