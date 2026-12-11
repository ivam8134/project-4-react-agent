"""Evaluation of the agent and of the baseline on a CSV test set.

Step 1 (run):      python evaluate.py --mode agent
                   python evaluate.py --mode baseline
Step 2 (review):   open results/results_<mode>.csv, fill manual_correct (yes/no)
                   and human_score (1-5), after checking each answer against the source.
Step 3 (summary):  python evaluate.py --mode agent --summary
"""
import argparse
import csv
import os
import re

from agent import react, save_trace
from baseline import plain_answer

FIELDS = ["question", "type", "expected_answer", "expected_tool", "model_answer", "status",
          "steps", "tools_used", "tool_ok", "auto_match", "manual_correct", "human_score", "notes"]


def normalize(text):
    """Lowercase and keep only letters, digits, dots and spaces."""
    return " ".join(re.sub(r"[^\w\s.]", " ", text.lower()).split())


def auto_match(expected, answer):
    """Rough check: is the expected answer written in the model answer?
    This is only a HINT. The real success rate uses the manual_correct column."""
    return "yes" if normalize(expected) in normalize(answer) else "no"


def run(mode, csv_path, model, limit):
    """Run every question and write results/results_<mode>.csv (and JSON traces for the agent)."""
    os.makedirs("results", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))[:limit]
    out = []
    for i, row in enumerate(rows, 1):
        print(f"\n===== Question {i}/{len(rows)} =====")
        if mode == "agent":
            result = react(row["question"], model=model)
            save_trace(result, f"logs/eval_{i:02d}.json")
            answer, status, steps = result["answer"], result["status"], result["steps"]
            used = result["tools_used"]
            tool_ok = "yes" if row["expected_tool"] in used else "no"
        else:
            try:
                answer, status = plain_answer(row["question"], model), "ok"
            except Exception as e:
                answer, status = f"LLM error: {e}", "llm_error"
            steps, used, tool_ok = 0, [], "n/a"
            print(row["question"], "->", answer)
        out.append({"question": row["question"], "type": row["type"],
                    "expected_answer": row["expected_answer"], "expected_tool": row["expected_tool"],
                    "model_answer": answer, "status": status, "steps": steps,
                    "tools_used": " ".join(used), "tool_ok": tool_ok,
                    "auto_match": auto_match(row["expected_answer"], answer),
                    "manual_correct": "", "human_score": "", "notes": ""})
    path = f"results/results_{mode}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(out)
    print(f"\nSaved {path}. Now review it manually (manual_correct, human_score).")


def summary(mode):
    """Compute the metrics from the reviewed CSV file."""
    rows = list(csv.DictReader(open(f"results/results_{mode}.csv", encoding="utf-8")))
    n = len(rows)
    reviewed = [r for r in rows if r["manual_correct"].strip().lower() in ("yes", "no")]
    print(f"Mode: {mode} | questions: {n} | manually reviewed: {len(reviewed)}")
    if len(reviewed) < n:
        print("WARNING: some rows are not reviewed. Success rate below uses reviewed rows only.")
    if reviewed:
        ok = sum(r["manual_correct"].strip().lower() == "yes" for r in reviewed)
        print(f"Success rate (manual): {ok}/{len(reviewed)} = {ok / len(reviewed):.2f}")
    print(f"Auto-match hint (not final): {sum(r['auto_match'] == 'yes' for r in rows)}/{n}")
    if mode == "agent":
        print(f"Average steps: {sum(int(r['steps']) for r in rows) / n:.2f}")
        print(f"Tool accuracy: {sum(r['tool_ok'] == 'yes' for r in rows)}/{n}")
        print("Status counts:", {s: sum(r['status'] == s for r in rows) for s in set(r['status'] for r in rows)})
    scores = [int(r["human_score"]) for r in rows if r["human_score"].strip().isdigit()]
    if scores:
        print(f"Human reasoning score (1-5): {sum(scores) / len(scores):.2f} ({len(scores)} rated)")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["agent", "baseline"], default="agent")
    p.add_argument("--csv", default="data/test_questions_10.csv")
    p.add_argument("--model", default="llama3")
    p.add_argument("--limit", type=int, default=100)
    p.add_argument("--summary", action="store_true")
    a = p.parse_args()
    summary(a.mode) if a.summary else run(a.mode, a.csv, a.model, a.limit)
