# Project 4 — ReAct Agent with Tools for Web Research

LLM module, Ferhat Abbas University Sétif 1 — Prof. A. Moussaoui.
Group members: <FILL IN: names + student IDs>

A local agent (Ollama + Llama 3) that answers questions by looping
**Thought -> Action -> Observation** until it gives a **Final Answer** (max 8 steps).
Tools: `search` (DuckDuckGo), `read` (web page text, 3000 chars), `calc` (safe calculator).
No paid API is used.

## Installation (terminal, inside this folder)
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
```

## Evaluate
```
python evaluate.py --mode agent        # agent with tools
python evaluate.py --mode baseline     # plain LLM, no tools
# open results/results_<mode>.csv, check each answer against the "source" column,
# fill manual_correct (yes/no) and human_score (1-5), then:
python evaluate.py --mode agent --summary
python evaluate.py --mode baseline --summary
```

## Tests (no internet / no Ollama needed)
```
python -m pytest -q
```

## Files
`main.py` CLI | `agent.py` ReAct loop | `tools.py` search/read/calc | `prompts.py` prompts |
`evaluate.py` metrics | `baseline.py` plain LLM | `data/` test questions | `logs/` JSON traces | `results/` result CSVs

## Metrics
- Success rate = correct answers / questions (manual check, `auto_match` is only a hint)
- Average steps = mean number of loop steps per question
- Tool accuracy = questions where the expected tool (`expected_tool` column) was actually used / questions
- Human score = reasoning quality 1–5, rated by hand from the JSON trace

## Safety
Web pages are treated as untrusted data: the system prompt forbids following them, and `read` adds a
warning when a page contains instruction-like text. `calc` uses `ast` (never `eval`).
Max 8 steps, repeated identical actions are blocked.

## Tools used
<FILL IN: declare any AI assistant used for code/report, as required by the regulations (section 3.9).>
