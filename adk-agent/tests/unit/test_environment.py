"""Модульні тести детермінованого інструмента ADK-агента."""

from app.agent import root_agent
from app.environment import NOT_FOUND, lookup_uml_diagram


def test_existing_diagram() -> None:
    assert lookup_uml_diagram("Sequence").startswith("sequence:")


def test_unknown_diagram() -> None:
    assert lookup_uml_diagram("timing").startswith(NOT_FOUND)


def test_agent_has_tool() -> None:
    assert lookup_uml_diagram in root_agent.tools
