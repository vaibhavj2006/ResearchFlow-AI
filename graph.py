"""
Agent Graph (v2) — planner → researcher → critic → writer → fact_checker → followup → END
"""
import uuid
from langgraph.graph import StateGraph, END
from agents.state import ResearchState
from agents.planner import planner_node
from agents.researcher import researcher_node
from agents.critic import critic_node, should_retry
from agents.writer import writer_node
from agents.fact_checker import fact_checker_node
from agents.followup import followup_generator_node


def build_graph():
    graph = StateGraph(ResearchState)
    graph.add_node("planner",      planner_node)
    graph.add_node("researcher",   researcher_node)
    graph.add_node("critic",       critic_node)
    graph.add_node("writer",       writer_node)
    graph.add_node("fact_checker", fact_checker_node)
    graph.add_node("followup",     followup_generator_node)

    graph.set_entry_point("planner")
    graph.add_edge("planner",    "researcher")
    graph.add_edge("researcher", "critic")
    graph.add_conditional_edges("critic", should_retry,
        {"researcher": "researcher", "writer": "writer"})
    graph.add_edge("writer",       "fact_checker")
    graph.add_edge("fact_checker", "followup")
    graph.add_edge("followup",     END)
    return graph.compile()


def run_agent(task: str, max_iterations: int = 3) -> dict:
    graph = build_graph()
    initial_state: ResearchState = {
        "task": task, "session_id": str(uuid.uuid4()), "session_name": task[:60],
        "compare_task": None, "compare_report": None,
        "subtasks": [], "research_data": [], "draft_report": "", "final_report": "",
        "critic_score": 0.0, "critic_feedback": "", "iteration": 0,
        "max_iterations": max_iterations, "fact_check_issues": "", "fact_check_stats": {},
        "followup_questions": [], "followup_answers": {}, "agent_thoughts": [], "status": "starting",
    }
    print(f"\n{'='*60}\nResearching: {task}\n{'='*60}\n")
    final_state = graph.invoke(initial_state)
    print(f"\nDone! Score: {final_state['critic_score']:.2f}\n")
    return final_state
