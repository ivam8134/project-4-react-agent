# Checkpoint 2 report — Project 4: ReAct Agent with Tools for Web Research
Group: <FILL IN> — December 4, 2026

## 1. Objective
Build an agent that searches the web, reads pages and calculates, showing Thought -> Action -> Observation,
and handles multi-hop questions (professor's PDF, pp. 78–82).

## 2. Current implementation
ReAct loop (agent.py), 3 tools (tools.py), CLI (main.py), JSON traces, evaluation + baseline scripts, 10-question dataset.

## 3. Architecture and technologies
See docs/architecture.md. Python, Ollama (Llama 3), requests, BeautifulSoup, DuckDuckGo HTML endpoint, pytest.

## 4. Implemented features
Max 8 steps; temperature 0; invalid-format and unknown-tool handling; loop blocking; safe calculator (ast);
timeouts and error handling in tools; prompt-injection warning; trace logging; baseline script.

## 5. Initial experimental results  (FILL IN WITH REAL RUN ONLY)
| Mode | Success rate | Avg steps | Tool accuracy | Human (1–5) |
|---|---|---|---|---|
| Plain LLM | ... | n/a | n/a | ... |
| ReAct agent | ... | ... | ... | ... |
Failures observed: <describe what really happened>

## 6. Screenshots to capture
(a) successful calc run, (b) successful search run, (c) a failure or max-steps case, (d) a JSON trace, (e) pytest passing, (f) results CSV.

## 7. Limitations
Only 10 factual questions, mostly easy (a plain LLM may already know many answers); DuckDuckGo HTML may be rate-limited;
8B local model may misformat actions; human scoring is subjective; code tested with a fake LLM for loop logic.

## 8. Remaining work until Dec 12
30-question set, baseline comparison, error analysis (8 cases), injection test, technical doc, report, slides, flash drive (.rar).
