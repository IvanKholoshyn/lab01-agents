"""Експеримент: 5 запитів типів A-E на one-shot і власному агенті.

Результати зберігаються в ../results/manual.json.
"""

import json
import time
from pathlib import Path

from agent.loop import run_agent
from agent.reasoning import MODEL, usage
from baseline import one_shot_answer
from main import save_trace

QUERIES = {
    "A": "Розкажи про діаграму класів UML.",
    "B": "Порівняй діаграму послідовності та діаграму станів.",
    "C": "Порівняй діаграми діяльності, станів і послідовності.",
    "D": "Опиши часову діаграму (timing diagram) UML.",
    "E": "Що таке UML і навіщо його використовують?",
}
PAUSE = 20  # секунд між запитами через ліміти безкоштовного рівня


def main() -> None:
    out = Path("..") / "results" / "manual.json"
    out.parent.mkdir(exist_ok=True)
    rows = []
    for kind, query in QUERIES.items():
        for system in ("one-shot", "manual-agent"):
            print(f"\n=== {kind} / {system}: {query}")
            tokens, started = usage["total_tokens"], time.perf_counter()
            row = {"type": kind, "query": query, "system": system, "model": MODEL}
            try:
                if system == "one-shot":
                    row.update(answer=one_shot_answer(query), llm_calls=1, actions=0)
                else:
                    state = run_agent(query)
                    save_trace(state, f"experiment_{kind}")
                    row.update(
                        answer=state.final_answer,
                        llm_calls=state.llm_calls,
                        actions=sum(r["action"] == "lookup_uml_diagram" for r in state.trace),
                        stop_reason=state.stop_reason,
                    )
            except Exception as exc:  # зберігаємо помилку, щоб не втратити решту запусків
                row["error"] = str(exc)
                print("ERROR:", exc)
            row["seconds"] = round(time.perf_counter() - started, 2)
            row["total_tokens"] = usage["total_tokens"] - tokens
            rows.append(row)
            out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
            time.sleep(PAUSE)
    print(f"\nГотово: {out.resolve()}")


if __name__ == "__main__":
    main()
