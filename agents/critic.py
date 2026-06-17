"""
Critic Agent — THE SELF-CORRECTION LOOP
─────────────────────────────────────────
Evaluates research quality on a 0.0–1.0 scale.
  ≥ 0.75 → pass to Writer
  < 0.75 → send back to Researcher with specific feedback

This is the key differentiating feature of the pipeline.
"""
import re
from langchain_core.messages import HumanMessage, SystemMessage
from agents.state import ResearchState
from utils.llm import get_llm

llm = get_llm(temperature=0.1)   # low temp for consistent scoring

CRITIC_PROMPT = """You are a rigorous quality critic for research reports.

Original Task: {task}

Research Data Collected:
{research_data}

Evaluate this research on these criteria (each 0-20 points):
1. COVERAGE: Are all key aspects of the topic addressed?
2. DEPTH: Is the analysis specific, not generic or vague?
3. ACCURACY: Are claims plausible and well-reasoned?
4. STRUCTURE: Is the information organized logically?
5. ACTIONABILITY: Does it provide useful, specific insights?

Respond in EXACTLY this format:
SCORE: [0.0 to 1.0]
FEEDBACK: [2-3 sentences of specific, actionable feedback on what to improve]
PASS: [YES if score >= 0.75, NO otherwise]

Be strict. Generic, surface-level research should score below 0.75.
"""


def critic_node(state: ResearchState) -> dict:
    """LangGraph node: scores research and decides pass/fail."""
    task = state["task"]
    research_data = state.get("research_data", [])
    iteration = state.get("iteration", 0)

    combined = "\n\n".join(research_data[-10:])   # last 10 chunks

    thought = f"🧐 Critic: Reviewing research (iteration {iteration + 1})..."
    print(thought)

    response = llm.invoke([
        SystemMessage(content="You are an exacting quality critic. Be strict and specific."),
        HumanMessage(content=CRITIC_PROMPT.format(
            task=task,
            research_data=combined[:6000],   # stay within context window
        ))
    ])

    text = response.content.strip()

    # Parse score
    score_match = re.search(r"SCORE:\s*([\d.]+)", text)
    score = float(score_match.group(1)) if score_match else 0.5

    # Parse feedback
    feedback_match = re.search(r"FEEDBACK:\s*(.+?)(?=PASS:|$)", text, re.DOTALL)
    feedback = feedback_match.group(1).strip() if feedback_match else text

    passed = score >= 0.75

    thoughts = [
        thought,
        f"📊 Quality score: {score:.2f}/1.00 {'✅ PASS' if passed else '❌ RETRY'}",
        f"💬 Feedback: {feedback[:200]}...",
    ]

    print(f"  Score: {score:.2f} | Pass: {passed}")

    return {
        "critic_score": score,
        "critic_feedback": feedback,
        "iteration": iteration + 1,
        "agent_thoughts": thoughts,
        "status": "critic_pass" if passed else "critic_fail",
    }


def should_retry(state: ResearchState) -> str:
    """
    LangGraph conditional edge — THE SELF-CORRECTION DECISION.
    Returns the name of the next node.
    """
    score = state.get("critic_score", 0.0)
    iteration = state.get("iteration", 0)
    max_iterations = state.get("max_iterations", 3)

    if score >= 0.75:
        return "writer"
    if iteration >= max_iterations:
        print(f"⚠️  Max iterations ({max_iterations}) reached. Proceeding anyway.")
        return "writer"
    return "researcher"   # loop back!
