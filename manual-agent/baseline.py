"""Базова лінія: один виклик LLM без циклу, дій і середовища."""

from agent.reasoning import MODEL, count_tokens, get_client


def one_shot_answer(goal: str) -> str:
    response = get_client().models.generate_content(model=MODEL, contents=goal)
    count_tokens(response)
    return response.text
