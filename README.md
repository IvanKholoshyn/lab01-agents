# lab01-agents

Лабораторна робота № 1: власний AI-агент і той самий агент на Google ADK.
Предметна область (варіант 16): діаграми UML 2.5.

- `manual-agent/` - власний цикл Observe, Reason, Act, Evaluate без фреймворку.
- `adk-agent/` - агент на Google ADK з інструментом `lookup_uml_diagram`.
- `results/` - результати експерименту.

Модель: `gemini-3.5-flash-lite` (`gemini-3.8-flash` під час виконання повертала HTTP 503).
Паспорт агента: [AGENT-CARD.md](AGENT-CARD.md).

Ключ Gemini API зберігається лише у файлах `.env` (не комітяться).

## manual-agent

    cd manual-agent
    cp .env.example .env        # вписати ключ
    uv sync
    uv run pytest
    uv run python main.py "Порівняй діаграму послідовності та діаграму станів."
    uv run python demo_max_steps.py
    uv run python experiment.py

## adk-agent

    cd adk-agent
    cp .env.example .env        # вписати ключ
    agents-cli install
    agents-cli lint
    uv run --env-file .env pytest tests/unit tests/integration
    agents-cli playground
    agents-cli run "Порівняй діаграми класів і об'єктів."
    uv run --env-file .env python experiment_adk.py
