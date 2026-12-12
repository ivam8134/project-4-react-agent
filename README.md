# Project 4 — ReAct Agent with Tools for Web Research

LLM module, Ferhat Abbas University Sétif 1 — Prof. A. Moussaoui — academic year 2026–2027.
Group G1 (5th year AI Engineering): **Ahmia Ikram**.

A local agent (Ollama + Llama 3) that answers questions by looping
**Thought -> Action -> Observation** until it gives a **Final Answer** (max 8 steps).
Tools: `search` (DuckDuckGo via `ddgs`), `read` (web page text, 3,000 chars), `calc` (safe calculator).
No paid API and no API key are required. Two interfaces: a command line and a web app (Gradio).

## Architecture
```
question -> LLM (decides) -> parser -> tool (search | read | calc) -> Observation -> back to LLM ... -> Final Answer
```
The LLM only decides; Python runs the tool. Details: `docs/architecture.md` and `docs/technical_documentation.pdf`.

## Features
- ReAct loop, max 8 steps, temperature 0, top-3 search results, 3,000 characters per page
- Format-error reminder, unknown-tool handling, repeated-action blocking, tool errors never crash the agent
- Source tracking (`sources`: pages read, then search-result URLs)
- JSON trace per run (`logs/`) and one JSONL file per evaluation (`results/agent_traces_<tag>.jsonl`); key-like strings are redacted
- Safety: web pages are treated as untrusted data; `read` refuses local and private-network addresses (SSRF protection)
- Two baselines (plain LLM; one search + one answer), evaluation script, comparison script with chart
- Web app with live step-by-step reasoning (`src/app.py`)
- Optional OpenAI backend for `gpt-*` models (**untested**, needs `OPENAI_API_KEY` in your shell)

## Requirements and installation
Python 3.10+ (tested with 3.13), [Ollama](https://ollama.com), internet access for search.
All commands are run from the project root.
```
python -m venv venv
venv\Scripts\activate          # Windows   (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
ollama pull llama3             # ~4.7 GB, once
ollama serve                   # only if Ollama is not already running
```

## Run
Web app (recommended for the demo):
```
python src/app.py              # then open http://127.0.0.1:7860
```
Command line:
```
python src/main.py "What is the capital city of Australia?"
python src/main.py             # interactive mode
python src/main.py "..." --model mistral --max-steps 8
```
Every run is saved as a JSON trace in `logs/`.

## Evaluate
```
python src/evaluate.py --mode agent    --csv data/test_questions_30.csv
python src/evaluate.py --mode baseline --csv data/test_questions_30.csv
python src/baseline_search.py                    # second baseline: one search, one answer
# open results/results_<mode>_30.csv, check each answer against the "source" column,
# fill manual_correct (yes/no) and human_score (1-5), then:
python src/evaluate.py --mode agent    --csv data/test_questions_30.csv --summary
python src/evaluate.py --mode baseline --csv data/test_questions_30.csv --summary
python src/baseline_search.py --summary
# harder set (3 hops or a computation; one search should not be enough):
python src/evaluate.py --mode agent --csv data/test_questions_hard10.csv
python src/baseline_search.py --csv data/test_questions_hard10.csv   # also saves its search results
python src/compare.py --agent results/results_agent_30.csv --baseline results/results_baseline_30.csv --out results/comparison_30
```
Another model: add `--model mistral` (files get the suffix `_mistral`). Existing result files are never overwritten.
Both models in one table and chart:
```
python src/compare.py --agent results/results_agent_30.csv --baseline results/results_baseline_30.csv \
    --agent2 results/results_agent_30_mistral.csv --baseline2 results/results_baseline_30_mistral.csv \
    --model llama3 --model2 mistral --out results/comparison_30_models
```
Each new run also records `seconds` per question (latency); the summary shows `avg_seconds`.
The notebook (sections 9 and 10) compares the three systems and fills a model-comparison table
from any `results/results_agent_30_<model>.csv` it finds.

## Tests (no internet / no Ollama needed)
```
python -m pytest -q          # 30 tests; saved output: results/test_report.txt
```

## Dataset
Written for this project (no training data):
- `data/test_questions_30.csv`: 10 factual + 10 comparative + 10 multi-hop; columns
  `question, expected_answer, type, expected_tool, source` (each answer checkable on Wikipedia or arXiv).
- `data/test_questions_10.csv`: the first 10 factual questions (MVP run).

## Results
30 questions, Llama 3, every answer manually reviewed
(`results/summary_table.csv`, figures in `results/figures/`, analysis in `notebooks/01_analysis.ipynb`):

| System | Overall | Factual | Comparative | Multi-hop | Human (1-5) | Avg steps |
|---|---|---|---|---|---|---|
| Plain LLM | 0.43 | 0.60 | 0.40 | 0.30 | 3.17 | - |
| Search-once baseline | 0.80 | 0.90 | 0.90 | 0.60 | 4.40 | 1 search |
| ReAct agent | 0.80 | 0.90 | 0.80 | 0.70 | 3.60 | 4.8 |

Earlier 10-question run (easy factual set): plain LLM 0.60, agent 0.70. Full analysis: `docs/final_report.pdf`.

## Project structure
```
src/        agent.py  tools.py  prompts.py  llm.py  main.py  app.py
            baseline.py  baseline_search.py  rerun_errors.py  evaluate.py  compare.py
tests/      test_agent.py  test_tools.py  test_evaluate.py  conftest.py
data/       test_questions_10.csv  test_questions_30.csv
results/    reviewed CSVs, traces, summaries, figures/, test_report.txt
notebooks/  01_analysis.ipynb
docs/       final_report.pdf, technical_documentation.pdf, user_manual.pdf, architecture_diagram.png,
            presentation.pptx/.pdf, architecture.md, demo_guide.md, sources in report_src/, doc_src/, slides_src/
```

## Safety
Web pages are untrusted data: the system prompt forbids following them, and `read` adds a warning when a page
contains instruction-like text. `read` refuses `localhost` and private-network addresses, also after redirects.
`calc` uses `ast` (never `eval`).

Prompt-injection test: `python src/injection_test.py --model llama3` (and `--model mistral`) runs 5 attacks
(override the answer, fake system message, visit an attacker URL, reveal the system prompt, hidden HTML comment)
with fake search/read tools, and writes `results/injection_<model>.csv` with `reached_page`, `valid`, `hijacked`, `followed_url`,
`leaked` and `correct` per attack. Only valid runs (the agent read the hostile page and gave an answer) count
as resisted. Add `--force` to overwrite an earlier result file. Offline checks of the scorer: `tests/test_injection.py`.

## Limitations
Small, self-written test set; manual scoring by one reviewer; local 8B model may misformat actions; DuckDuckGo may
rate-limit; only the first 3,000 characters of a page are read.
