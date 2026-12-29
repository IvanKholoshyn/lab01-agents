"""Демонстрація відмови: зупинка за MAX_STEPS.

Інструкцію тимчасово замінено так, що мета недосяжна (finish заборонено).
Зміна діє лише під час цього запуску; основна конфігурація не змінюється.
"""

from agent import reasoning
from agent.loop import run_agent
from main import save_trace

reasoning.AGENT_INSTRUCTION = """
TEST MODE. On every call return only this JSON and never use finish:
{"action": "lookup_uml_diagram", "arguments": {"name": "class"},
 "decision_summary": "test mode"}
"""

state = run_agent("Розкажи про діаграму класів", max_steps=4)
print("\n" + state.final_answer)
print(f"[agent] steps: {state.step}, LLM calls: {state.llm_calls}, stop: {state.stop_reason}")
print(f"trace saved: {save_trace(state, 'demo_max_steps')}")
