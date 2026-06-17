"""
Planner Agent
─────────────
Takes the user's high-level task and breaks it into
3–5 focused research subtasks.
"""
from langchain_core.messages import HumanMessage
from agents.state import ResearchState
from utils.llm import get_llm

llm = get_llm(temperature=0.2)

PLANNER_PROMPT = """You are an expert research planner.

Break the following research task into 3-5 focused subtasks.
Each subtask should be specific, researchable, and together they should fully cover the topic.

Task: {task}

Return ONLY a numbered list of subtasks, nothing else.
Example format:
1. Analyze current market size and growth rates
2. Identify key players and competitive landscape
3. Research regulatory environment and policy changes
"""


def planner_node(state: ResearchState) -> dict:
    """LangGraph node: generates subtasks from the main task."""
    task = state["task"]

    thought = f"🧠 Planner: Breaking '{task}' into subtasks..."
    print(thought)

    response = llm.invoke([
        HumanMessage(content=PLANNER_PROMPT.format(task=task))
    ])

    subtasks_text = response.content.strip()
    subtasks = [
        line.split(".", 1)[-1].strip()
        for line in subtasks_text.splitlines()
        if line.strip() and line[0].isdigit()
    ]

    return {
        "subtasks": subtasks,
        "agent_thoughts": [thought, f"📋 Subtasks: {subtasks}"],
        "status": "planning_done",
        "iteration": 0,
    }
