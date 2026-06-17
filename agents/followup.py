"""
Follow-Up Question Generator
─────────────────────────────
After the report is written and fact-checked, generates 5 smart
follow-up questions the user might want to explore next.
Also answers them on demand via the API.
"""
from langchain_core.messages import HumanMessage, SystemMessage
from agents.state import ResearchState
from utils.llm import get_llm

llm = get_llm(temperature=0.6)

FOLLOWUP_PROMPT = """Based on this research report, generate exactly 5 insightful follow-up questions
that a researcher or analyst would naturally want to explore next.

Questions should:
- Go deeper on specific findings
- Explore implications not covered
- Compare with related topics
- Investigate future scenarios

Report summary (first 2000 chars):
{report}

Return ONLY a numbered list of 5 questions, nothing else.
"""

ANSWER_PROMPT = """You are an expert analyst. Answer this follow-up question based on the research context.

Original Research Topic: {task}

Research Report:
{report}

Follow-up Question: {question}

Provide a focused, specific answer in 2-3 paragraphs. Be concrete, not generic.
"""


def followup_generator_node(state: ResearchState) -> dict:
    """Generate suggested follow-up questions."""
    report = state.get("final_report", "")
    if not report:
        return {"followup_questions": [], "agent_thoughts": []}

    thought = "💡 Generating follow-up questions..."
    print(thought)

    response = llm.invoke([
        HumanMessage(content=FOLLOWUP_PROMPT.format(report=report[:2000]))
    ])

    lines = response.content.strip().splitlines()
    questions = [
        line.split(".", 1)[-1].strip()
        for line in lines
        if line.strip() and line[0].isdigit()
    ][:5]

    return {
        "followup_questions": questions,
        "agent_thoughts": [thought, f"💡 Generated {len(questions)} follow-up questions."],
        "status": "complete",
    }


def answer_followup(task: str, report: str, question: str) -> str:
    """Answer a specific follow-up question (called via API, not a graph node)."""
    response = llm.invoke([
        SystemMessage(content="You are an expert research analyst."),
        HumanMessage(content=ANSWER_PROMPT.format(
            task=task, report=report[:5000], question=question
        ))
    ])
    return response.content.strip()
