"""
Writer Agent
────────────
Takes all research chunks (potentially from multiple researcher iterations)
and compiles a polished, structured final report.
"""
from langchain_core.messages import HumanMessage, SystemMessage
from agents.state import ResearchState
from utils.llm import get_llm

llm = get_llm(temperature=0.5)

WRITER_PROMPT = """You are an expert report writer producing a professional research report.

Task: {task}
Quality Score Achieved: {score:.2f}/1.00
Research Iterations: {iterations}

Research Data:
{research_data}

Write a comprehensive, well-structured report with these sections:
1. Executive Summary (2-3 paragraphs)
2. Key Findings (organized by theme)
3. Detailed Analysis (expand on each major area)
4. Trends & Outlook
5. Conclusions & Recommendations

Use professional language. Be specific — include data points, examples, and concrete insights.
Format with clear headings using ## for sections and ### for subsections.
"""


def writer_node(state: ResearchState) -> dict:
    """LangGraph node: writes the final polished report."""
    task = state["task"]
    research_data = state.get("research_data", [])
    score = state.get("critic_score", 0.0)
    iterations = state.get("iteration", 1)

    thought = "✍️  Writer: Compiling final report..."
    print(thought)

    combined = "\n\n".join(research_data)

    response = llm.invoke([
        SystemMessage(content="You are a professional research report writer. Be thorough and precise."),
        HumanMessage(content=WRITER_PROMPT.format(
            task=task,
            score=score,
            iterations=iterations,
            research_data=combined[:8000],
        ))
    ])

    report = response.content.strip()

    return {
        "final_report": report,
        "agent_thoughts": [thought, "📄 Final report compiled successfully."],
        "status": "complete",
    }
