# Live demo guide (checkpoint)

## Before (10 min)
1. `ollama list` shows llama3. If not: `ollama pull llama3`.
2. Open a terminal in the project folder, activate the venv.
3. `python -m pytest -q` -> 11 passed.
4. Run all 3 demo questions once at home; keep a screenshot of each.
5. Check internet. If search fails, show `logs/` traces from the earlier run.

## Demo questions
1. `python main.py "Compute 17% of 2350."` -> uses calc, answer 399.5 (shows tool selection, 2 steps)
2. `python main.py "In what year did the Berlin Wall fall?"` -> search, final answer 1989
3. `python main.py "Who was the first president of Algeria?"` -> search (maybe read), Ahmed Ben Bella
(Expected workflow is typical, not guaranteed: show what actually happens, including any error.)

## What to say (30 s)
"The LLM decides an action, Python runs the tool, the result goes back as an observation, and this repeats
until a final answer or 8 steps. Three tools: search, read, calc. Local Llama 3, no paid API. Each run is
saved as a JSON trace. Web pages are treated as untrusted data."

## What to show
Terminal run -> JSON file in logs/ -> data/test_questions_10.csv -> tests passing -> first evaluation numbers.
