from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from .environment import lookup_uml_diagram

MODEL = "gemini-3.5-flash-lite"

INSTRUCTION = """
ROLE: навчальний агент із діаграм UML 2.5 для студентів-програмістів.

PURPOSE: відповідати на питання про конкретні діаграми UML лише на основі
перевірених даних, які повертає інструмент lookup_uml_diagram.

LANGUAGE: українська, якщо користувач не попросив іншу мову.

BEHAVIOR RULES:
1. Перед відповіддю про конкретну діаграму виклич lookup_uml_diagram для кожної
   згаданої діаграми окремо.
2. Передавай в інструмент англійський ідентифікатор діаграми (class, use-case,
   state, sequence тощо).
3. Якщо результат починається з NOT_FOUND, прямо скажи, що перевірених даних
   немає, і не добудовуй відповідь із власних знань.
4. У відповіді про конкретні діаграми використовуй лише факти з результатів
   інструмента.
5. На загальні питання (що таке UML взагалі) відповідай коротко без інструмента.
6. Не викликай інструмент повторно з тим самим аргументом.

LIMITATIONS: не малюєш діаграми і не виконуєш дій, для яких немає інструментів;
не вигадуєш джерел. Єдине джерело даних про діаграми: інструмент.
"""

root_agent = Agent(
    # Keep in sync with create_params.root_agent_name in agents-cli-manifest.yaml
    name="adk_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=5, initial_delay=10),
    ),
    instruction=INSTRUCTION,
    tools=[lookup_uml_diagram],
)

app = App(
    root_agent=root_agent,
    name="app",
)
