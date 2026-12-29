"""Компонент прийняття рішень: LLM як політика policy(state) -> action."""

import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from .errors import DecisionError

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

AGENT_INSTRUCTION = """
You are the decision component of a small educational AI agent about UML 2.5 diagrams.
You do not chat. On every call you choose exactly one action.

Available actions:
1. lookup_uml_diagram
   Use it when verified information about one UML diagram type is needed.
   Arguments: {"name": string} English identifier, e.g. "class", "use-case", "state", "sequence"
2. finish
   Use it when the verified observations are enough to reach the goal,
   when the environment reported that the information does not exist,
   or when the goal is a general question that names no specific diagram type.
   Arguments: {"answer": string} final answer in Ukrainian

Return valid JSON only:
{"action": "lookup_uml_diagram | finish",
 "arguments": {...},
 "decision_summary": "one short sentence: why this action"}

Rules:
- If the goal names specific diagrams (a comparison too), you MUST look up every one of them
  before finish. A comparison of named diagrams is NOT a general question.
- For facts about specific diagrams use only VERIFIED OBSERVATIONS, never your own knowledge.
- Look up one diagram per step.
- If an observation starts with NOT_FOUND, the final answer must only say that there is no
  verified information about that diagram. Do NOT describe it from your own knowledge.
- If an observation starts with ERROR, fix your previous decision.
- Do not repeat a lookup that is already present in the observations.
- decision_summary is one sentence; do not reveal hidden chain-of-thought.
"""

_client: genai.Client | None = None

# Лічильник токенів усіх викликів моделі (для оцінки ціни агентності).
usage = {"total_tokens": 0}


def get_client() -> genai.Client:
    """Лінива ініціалізація: тести без мережі імпортують модуль без ключа."""
    global _client
    if _client is None:
        # Повторні спроби з паузою на випадок HTTP 429/5xx безкоштовного рівня.
        _client = genai.Client(
            http_options=types.HttpOptions(
                retry_options=types.HttpRetryOptions(attempts=5, initial_delay=10)
            )
        )
    return _client


def count_tokens(response) -> None:
    meta = getattr(response, "usage_metadata", None)
    if meta and meta.total_token_count:
        usage["total_tokens"] += meta.total_token_count


def build_observation(goal: str, observations: list[str], step: int, max_steps: int) -> str:
    """OBSERVE: формує те, що бачить модель на поточному кроці."""
    known = "\n".join(f"- {item}" for item in observations) or "None yet."
    return (
        f"GOAL:\n{goal}\n\n"
        f"CURRENT STEP: {step} of {max_steps}\n\n"
        f"VERIFIED OBSERVATIONS:\n{known}\n\n"
        "AVAILABLE ACTIONS: lookup_uml_diagram, finish\n"
        "Choose the next action."
    )


def parse_decision(text: str | None) -> dict:
    """Перетворює текст відповіді моделі на словник або піднімає DecisionError."""
    try:
        decision = json.loads(text)
    except (json.JSONDecodeError, TypeError) as exc:
        raise DecisionError(f"invalid JSON from model: {exc}") from exc
    if not isinstance(decision, dict):
        raise DecisionError("decision must be a JSON object")
    return decision


def get_decision(goal: str, observations: list[str], step: int, max_steps: int) -> dict:
    """REASON: один виклик LLM повертає одне структуроване рішення."""
    prompt = build_observation(goal, observations, step, max_steps)
    response = get_client().models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=AGENT_INSTRUCTION,
            response_mime_type="application/json",
        ),
    )
    count_tokens(response)
    return parse_decision(response.text)
