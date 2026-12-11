"""Baseline: the plain LLM answers WITHOUT any tool."""
from prompts import BASELINE_PROMPT


def plain_answer(question, model="llama3"):
    """Ask the local LLM directly (no search, no read, no calc)."""
    import ollama
    prompt = BASELINE_PROMPT.format(question=question)
    response = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}],
                           options={"temperature": 0.0})
    return response["message"]["content"].strip()
