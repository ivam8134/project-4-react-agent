# Architecture

```
User question
   |
   v
 LLM (Llama 3, Ollama, temperature 0)  <---------------+
   |  writes "Thought" + "Action: tool(arg)"            |
   v                                                    |
 Python parser (agent.parse_output)                     |
   |-- Final Answer -> stop                             |
   |-- invalid / unknown tool -> error observation -----+
   v                                                    |
 Tool execution (tools.py): search | read | calc         |
   v                                                    |
 Observation (text) -> appended to the conversation ----+
```
- The LLM only *decides*; Python *executes* the tool and returns the observation.
- Stop word "Observation:" prevents the model from inventing tool results.
- Protections: max 8 steps; repeated identical action blocked; invalid format answered with a reminder;
  tool errors returned as observations; pages = untrusted data.
- Every run is saved as JSON in logs/ (step, thought, action, tool, input, observation, final answer, status).
