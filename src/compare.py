"""Compare reviewed result files (plain LLM baseline vs ReAct agent, and optionally other models).

Usage:
  python src/compare.py --agent results/results_agent.csv --baseline results/results_baseline.csv --out results/comparison_10
  python src/compare.py --agent results/results_agent_30.csv --baseline results/results_baseline_30.csv --out results/comparison_30

Only rows with manual_correct = yes/no are used. Nothing is invented: unreviewed files give "pending".
Outputs: <out>.csv (table) and <out>.png (bar chart, needs matplotlib).
"""
import argparse
import csv
import os

from evaluate import compute_summary


def load(path):
    """Read a result CSV (BOM-safe). Return None if the file does not exist."""
    if not path or not os.path.exists(path):
        return None
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def line(name, rows, mode):
    """One comparison row; 'pending' when the file is missing or not reviewed."""
    if rows is None:
        return {"system": name, "status": "pending (no result file)"}
    s = compute_summary(rows, mode)["overall"]
    if s["reviewed"] == 0:
        return {"system": name, "status": "pending (not reviewed)", "questions": s["questions"]}
    return {"system": name, "status": "done", "questions": s["questions"], "reviewed": s["reviewed"],
            "success_rate": s.get("success_rate"), "avg_steps": s.get("avg_steps", ""),
            "tool_accuracy": s.get("tool_accuracy", ""), "human_score_avg": s.get("human_score_avg", "")}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--agent", required=True)
    p.add_argument("--baseline", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    table = [line("Plain LLM (llama3)", load(a.baseline), "baseline"),
             line("ReAct agent (llama3)", load(a.agent), "agent")]
    cols = ["system", "status", "questions", "reviewed", "success_rate", "avg_steps",
            "tool_accuracy", "human_score_avg"]
    with open(a.out + ".csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(table)
    for r in table:
        print(r)
    done = [r for r in table if r["status"] == "done"]
    if done:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        names = [r["system"] for r in done]
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
        ax[0].bar(names, [r["success_rate"] for r in done], color=["#888", "#2a6fdb"][:len(done)] if len(done) == 2 else "#2a6fdb")
        ax[0].set_ylim(0, 1); ax[0].set_title("Success rate (manual)")
        hs = [r["human_score_avg"] or 0 for r in done]
        ax[1].bar(names, hs, color=["#888", "#2a6fdb"][:len(done)] if len(done) == 2 else "#2a6fdb")
        ax[1].set_ylim(0, 5); ax[1].set_title("Human score (1-5)")
        for x in ax:
            x.tick_params(axis="x", labelsize=8)
        plt.tight_layout()
        plt.savefig(a.out + ".png", dpi=150)
        print("Saved", a.out + ".png")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # run from the project root
    main()
