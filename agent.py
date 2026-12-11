"""The ReAct agent: Thought -> Action -> Observation -> ... -> Final Answer."""
import json
import re
from datetime import datetime

from prompts import SYSTEM_PROMPT, FORMAT_REMINDER
from tools import TOOLS


def ask_llm(messages, model):
    """Send the conversation to the local Ollama model and return its text reply.
    The stop word 'Observation:' prevents the model from inventing observations."""
    import ollama
    response = ollama.chat(model=model, messages=messages,
                           options={"temperature": 0.0, "stop": ["Observation:"]})
    return response["message"]["content"]


def parse_output(text):
    """Read the model output. Returns a dict with kind = 'final', 'action' or 'invalid'."""
    action = re.search(r'Action:\s*(\w+)\((.*)\)\s*$', text, re.MULTILINE)
    final = re.search(r'Final Answer:\s*(.+)', text, re.DOTALL)
    thought = re.search(r'Thought:\s*(.+)', text)
    thought = thought.group(1).strip() if thought else ""

    # If both exist, the one that comes first wins.
    if action and (not final or action.start() < final.start()):
        arg = action.group(2).strip().strip('"').strip("'")
        return {"kind": "action", "thought": thought, "tool": action.group(1), "arg": arg}
    if final:
        return {"kind": "final", "thought": thought, "answer": final.group(1).strip()}
    return {"kind": "invalid", "thought": thought}


def react(question, model="llama3", max_steps=8, chat_fn=None, verbose=True):
    """Run the ReAct loop. Returns a dict: answer, status, steps, tools_used, trace.
    chat_fn can replace the LLM (used by the tests)."""
    chat_fn = chat_fn or ask_llm
    messages = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": "Question: " + question}]
    trace, tools_used, done_actions = [], [], set()
    answer, status = "Max steps reached. No reliable answer.", "max_steps"

    if verbose:
        print(f"\nQUESTION: {question}")

    for step in range(1, max_steps + 1):
        if verbose:
            print(f"\n--- Step {step}/{max_steps} ---")
        try:
            text = chat_fn(messages, model)
        except Exception as e:                          # Ollama not running, model missing...
            answer, status = f"LLM error: {e}", "llm_error"
            break

        parsed = parse_output(text)
        entry = {"step": step, "thought": parsed["thought"], "action": None,
                 "tool": None, "tool_input": None, "observation": None}

        if parsed["kind"] == "final":                   # the model is done
            answer = parsed["answer"]
            status = "ok" if tools_used else "answered_without_tools"
            entry["action"] = "final_answer"
            trace.append(entry)
            if verbose:
                print(f"Thought : {parsed['thought']}")
                print(f"FINAL ANSWER: {answer}")
            break

        if parsed["kind"] == "invalid":                 # wrong format: ask again
            observation = FORMAT_REMINDER
            entry["action"] = "invalid_output"
        else:
            tool, arg = parsed["tool"], parsed["arg"]
            entry.update(action=f'{tool}("{arg}")', tool=tool, tool_input=arg)
            if tool not in TOOLS:                       # unknown tool name
                observation = f"Unknown tool '{tool}'. Available tools: search, read, calc."
            elif (tool, arg) in done_actions:           # same action again = loop
                observation = "You already did this exact action. Try something different or give the Final Answer."
            else:
                done_actions.add((tool, arg))
                tools_used.append(tool)
                if verbose:
                    print(f"Thought : {parsed['thought']}")
                    print(f"Action  : {tool}(\"{arg}\")")
                observation = TOOLS[tool](arg)          # Python runs the tool

        entry["observation"] = observation
        trace.append(entry)
        if verbose:
            print("Observation:", observation[:500] + ("..." if len(observation) > 500 else ""))

        # give the observation back to the model for the next decision
        messages.append({"role": "assistant", "content": text})
        messages.append({"role": "user", "content": "Observation: " + observation})

    if verbose and status == "max_steps":
        print("\n" + answer)
    return {"question": question, "answer": answer, "status": status,
            "steps": len(trace), "tools_used": tools_used, "trace": trace}


def save_trace(result, path):
    """Save one run (question, every step, final answer, status) as a readable JSON file."""
    result = dict(result, saved_at=datetime.now().isoformat(timespec="seconds"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
