"""Експеримент: ті самі 5 запитів типів A-E на ADK-агенті.

Запуск: uv run --env-file .env python experiment_adk.py
Результати зберігаються в ../results/adk.json.
"""

import asyncio
import json
import time
from pathlib import Path

from google.adk.runners import InMemoryRunner
from google.genai import types

from app.agent import MODEL, app

QUERIES = {
    "A": "Розкажи про діаграму класів UML.",
    "B": "Порівняй діаграму послідовності та діаграму станів.",
    "C": "Порівняй діаграми діяльності, станів і послідовності.",
    "D": "Опиши часову діаграму (timing diagram) UML.",
    "E": "Що таке UML і навіщо його використовують?",
}
PAUSE = 20  # секунд між запитами через ліміти безкоштовного рівня


async def run_query(query: str) -> dict:
    runner = InMemoryRunner(app=app)
    session = await runner.session_service.create_session(
        app_name=app.name, user_id="student"
    )
    message = types.Content(role="user", parts=[types.Part.from_text(text=query)])
    llm_calls, tokens, trace, answer = 0, 0, [], ""
    async for event in runner.run_async(
        user_id="student", session_id=session.id, new_message=message
    ):
        if event.usage_metadata:  # одна відповідь моделі = один виклик LLM
            llm_calls += 1
            tokens += event.usage_metadata.total_token_count or 0
        for call in event.get_function_calls():
            trace.append({"call": call.name, "args": call.args})
        for response in event.get_function_responses():
            trace.append({"result": response.response})
        if event.is_final_response() and event.content and event.content.parts:
            answer = "".join(part.text or "" for part in event.content.parts)
    return {
        "answer": answer,
        "llm_calls": llm_calls,
        "actions": sum("call" in item for item in trace),
        "total_tokens": tokens,
        "trace": trace,
    }


async def main() -> None:
    out = Path("..") / "results" / "adk.json"
    out.parent.mkdir(exist_ok=True)
    rows = []
    for kind, query in QUERIES.items():
        print(f"\n=== {kind} / adk-agent: {query}")
        row = {"type": kind, "query": query, "system": "adk-agent", "model": MODEL}
        started = time.perf_counter()
        try:
            row.update(await run_query(query))
            print(json.dumps(row["trace"], ensure_ascii=False))
            print(row["answer"])
        except Exception as exc:  # зберігаємо помилку, щоб не втратити решту запусків
            row["error"] = str(exc)
            print("ERROR:", exc)
        row["seconds"] = round(time.perf_counter() - started, 2)
        rows.append(row)
        out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
        await asyncio.sleep(PAUSE)
    print(f"\nГотово: {out.resolve()}")


if __name__ == "__main__":
    asyncio.run(main())
