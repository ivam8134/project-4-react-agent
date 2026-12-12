# Live demo guide

## Before (10 min)
1. `ollama list` shows llama3. If not: `ollama pull llama3`.
2. Open a terminal in the project folder, activate the venv (`pip install -r requirements.txt`).
3. `python -m pytest -q` -> 23 passed.
4. Run all 3 demo questions once at home; keep a screenshot of each.
5. Check internet. If search fails, show `logs/` traces or `results/agent_traces_*.jsonl` from an earlier run.

## Demo questions
1. `python src/main.py "Compute 17% of 2350."` -> uses calc, answer 399.5
2. `python src/main.py "In what year did the Berlin Wall fall?"` -> search, final answer 1989
3. `python src/main.py "In what year did Algeria gain independence from France?"` -> in the reviewed 30-question run the agent
   got this one WRONG while the plain LLM and the search-once baseline got it right: a good, honest failure case to show.
(The workflow is not guaranteed: show what actually happens, including any error.)

## What to say (30 s)
"The LLM decides an action, Python runs the tool, the result goes back as an observation, and this repeats
until a final answer or 8 steps. Three tools: search, read, calc. Local Llama 3, no paid API. Each run is
saved as a JSON trace with its sources. Web pages are treated as untrusted data."

## What to show
Terminal run -> JSON file in logs/ -> data/test_questions_30.csv -> tests passing -> results/figures/fig1_success_by_type.png.
