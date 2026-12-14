# Study planner agent (CS586 M3, Track A)

Setup: python 3.12, `python -m venv .venv`, activate, then
`pip install -r requirements.txt`.
Copy `.env.example` to `.env` and set LLM_API_KEY (LLM_BASE_URL and LLM_MODEL are optional, default DeepSeek).

Run: `python agent.py normal` (the agent proposes a plan; type yes to approve, then plan.ics is written).
Check: `python checker.py plan.ics` (six rules).

Files: agent.py (tool-calling loop + trace log), tools.py (read_deadlines, get_busy, propose_plan, create_events),
sandbox.py (run_python, 10 s timeout, temp folder, no API keys), checker.py (six rules), free_slots.py (week 1 table), data/ (sample inputs).

Status: parsing, free slots, sandbox, tools, approval in code and the checker work (see the *_output.txt files).
The full agent run, the five test scenarios with traces and the demo video are not done yet.
