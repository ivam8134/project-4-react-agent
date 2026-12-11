# PROJECT_STATUS — Project 4 ReAct Agent (updated Dec 4, 2026)

## Phase 1 (MVP)
- [x] Code written: tools.py, agent.py, prompts.py, main.py, evaluate.py, baseline.py
- [x] 11 offline unit tests pass (calc safety, parsing, loop, max steps, unknown tool, LLM error)
- [x] 10-question dataset (data/test_questions_10.csv) — sources to be double-checked by you
- [ ] NOT YET TESTED on a real machine: live DuckDuckGo search, read on real pages, real Llama 3 via Ollama
      (my sandbox has no internet and no Ollama)
- [ ] Initial evaluation run (python evaluate.py --mode agent) — results must come from YOUR machine
- [ ] Fill docs/progress_report.md section 5 with real numbers and screenshots

## Phase 2 (next)
- 30-question dataset (10 factual / 10 comparative / 10 multi-hop), harder than the 10 so the baseline is not at 100%
- Baseline vs agent comparison, error analysis (8 cases), prompt-injection test page
- Optional: second local model (e.g. mistral) instead of GPT-4o-mini

## Phase 3: technical doc (8–12 p), report (15–20 p, 10+ refs), slides, flash-drive folder, .rar
## Known risks
- DuckDuckGo HTML endpoint may rate-limit or return no results; fallback idea: `pip install ddgs`
- Llama 3 8B may produce malformed actions; the loop handles it but success may drop
