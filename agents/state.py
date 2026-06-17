"""
State schema shared across all agents in the pipeline.
Extended with: fact-check results, follow-up Q&A, comparison mode, session metadata.
"""
from typing import TypedDict, Annotated, List, Optional, Dict, Any
import operator


class ResearchState(TypedDict):
    task: str
    session_id: str
    session_name: str

    compare_task: Optional[str]
    compare_report: Optional[str]

    subtasks: List[str]
    research_data: Annotated[List[str], operator.add]
    draft_report: str
    final_report: str

    critic_score: float
    critic_feedback: str
    iteration: int
    max_iterations: int

    fact_check_issues: str
    fact_check_stats: Dict[str, int]

    followup_questions: List[str]
    followup_answers: Dict[str, str]

    agent_thoughts: Annotated[List[str], operator.add]
    status: str
