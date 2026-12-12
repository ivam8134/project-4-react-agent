# PROJECT_STATUS — Project 4 ReAct Agent (updated Dec 11, 2026)

## Done and verified
- [x] Code: agent.py, tools.py, prompts.py, llm.py, main.py, baseline.py, evaluate.py, compare.py
- [x] 20 offline unit tests pass in the sandbox (`results/test_report.txt`); they use a fake LLM, not the real model
- [x] 10-question run on the group's machine (agent + baseline, Llama 3), manually reviewed: agent 7/10, baseline 6/10
- [x] `data/test_questions_30.csv` (10 factual / 10 comparative / 10 multi-hop), shape tested
- [x] Fixes (unit-tested only): double "Final Answer" cleaning, source tracking, JSONL traces + key redaction, tool-crash safety,
      calc-only-for-arithmetic prompt rule, whole-word auto_match, multi-tool accuracy, per-dataset output files
- [x] docs: error_analysis, final_report, presentation_slides, presentation_script, README, demo guide, progress report
- [x] `results/comparison_10.csv/.png`, `results/evaluation_summary_{agent,baseline}_10.json` (computed from the real 10-question CSVs)

## NOT done (needs Ollama + internet on your machine)
- [ ] Re-run the 10 questions with the new code (prompt and parsing changed) — optional but recommended
- [ ] Run the 30 questions: `python evaluate.py --mode agent|baseline --csv data/test_questions_30.csv`, then review the CSVs
- [ ] Verify the 30 expected answers against their sources
- [ ] Second model (GPT-4o-mini needs a key and is untested; or `--model mistral`)
- [ ] Prompt-injection test on a hostile page; fill sections 8.2/9/10/11 of the report and the error table with real traces
- [ ] Group names, "Tools used" declaration, screenshots, signature
- [ ] Deliverables required by the booklet that are NOT produced here: 15–20 page signed report (docs/final_report.md is shorter),
      8–12 page technical documentation, user manual, 10–15 slide .pptx/.pdf, demo_video.mp4, peer evaluations, flash drive + .rar

## Known risks
- `ddgs` may rate-limit; Llama 3 8B may misformat actions; the 30 expected answers are unverified against live sources
