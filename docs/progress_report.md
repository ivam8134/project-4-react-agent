# Checkpoint 2 report — Project 4: ReAct Agent with Tools for Web Research
Group: <FILL IN> — December 4, 2026 (updated December 11, 2026)

## 1. Objective
Build an agent that searches the web, reads pages and calculates, showing Thought -> Action -> Observation,
and handles multi-hop questions (professor's PDF, pp. 78–82).

## 2. Current implementation
ReAct loop (agent.py), 3 tools (tools.py), CLI (main.py), JSON/JSONL traces, evaluation + baseline + comparison scripts,
10-question and 30-question datasets.

## 3. Architecture and technologies
See docs/architecture.md. Python, Ollama (Llama 3), requests, BeautifulSoup, ddgs (DuckDuckGo), matplotlib, pytest.

## 4. Implemented features
Max 8 steps; temperature 0; invalid-format and unknown-tool handling; loop blocking; safe calculator (ast);
timeouts and error handling in tools; prompt-injection warning; source tracking; trace logging; baseline script.

## 5. Experimental results (real run, 10 factual questions, Llama 3, manual review)
| Mode | Success rate | Avg steps | Tool accuracy | Human (1–5) |
|---|---|---|---|---|
| Plain LLM | 0.60 (6/10) | n/a | n/a | 3.8 |
| ReAct agent | 0.70 (7/10) | 4.6 | 1.00 | 3.6 |

Failures observed: highest mountain in Africa (answered Kilimanjaro's height); first president of Algeria and chemical symbol
of gold (agent said "I could not find enough evidence"). Details: docs/error_analysis.md. The 30-question run is pending.

## 6. Screenshots to capture
(a) successful calc run, (b) successful search run, (c) a failure or max-steps case, (d) a JSON trace, (e) pytest passing, (f) results CSV.

## 7. Limitations
Only 10 factual questions in the evaluated run, mostly easy (a plain LLM already knows many answers); DuckDuckGo may be rate-limited;
8B local model may misformat actions; human scoring is subjective; loop logic is unit-tested with a fake LLM.

## 8. Remaining work until Dec 12
Run the 30-question set and review it, second-model comparison, injection test, technical documentation, signed report,
slides, flash drive (.rar).
