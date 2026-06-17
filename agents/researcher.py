"""
Researcher Agent
────────────────
Works through each subtask. Uses:
  1. Past memory from ChromaDB (free vector search)
  2. Optional Tavily web search (free tier)
  3. Falls back to LLM knowledge if no search key set
"""
import os
from langchain_core.messages import HumanMessage, SystemMessage
from agents.state import ResearchState
from utils.llm import get_llm
from utils.vector_store import search_past_research, store_research

llm = get_llm(temperature=0.4)

RESEARCH_PROMPT = """You are an expert research analyst with deep knowledge across many domains.

Research Task: {subtask}
Main Topic: {task}

Past Related Research (from memory):
{past_research}

Critic Feedback from Previous Attempt (if any):
{critic_feedback}

Provide a thorough, factual analysis of this subtask. Include:
- Key facts, statistics, and data points
- Current trends and developments
- Important nuances and complexities
- Cite types of sources that would support these claims

Be specific and detailed. Aim for 3-4 paragraphs of substantive content.
"""


def _web_search(query: str) -> str:
    """Try Tavily web search; return empty string if unavailable."""
    tavily_key = os.getenv("TAVILY_API_KEY")
    if not tavily_key:
        return ""
    try:
        from langchain_community.tools.tavily_search import TavilySearchResults
        tool = TavilySearchResults(max_results=3, tavily_api_key=tavily_key)
        results = tool.invoke(query)
        if isinstance(results, list):
            return "\n".join(r.get("content", "") for r in results)
        return str(results)
    except Exception as e:
        return f"[Search unavailable: {e}]"


def researcher_node(state: ResearchState) -> dict:
    """LangGraph node: researches all subtasks."""
    task = state["task"]
    subtasks = state["subtasks"]
    session_id = state["session_id"]
    critic_feedback = state.get("critic_feedback", "None yet")

    thoughts = []
    all_data = []

    for i, subtask in enumerate(subtasks):
        thought = f"🔍 Researcher [{i+1}/{len(subtasks)}]: {subtask}"
        print(thought)
        thoughts.append(thought)

        # 1. Retrieve past memory
        past = search_past_research(f"{task} {subtask}")
        past_context = "\n---\n".join(past[:3]) if past else "No prior research found."

        # 2. Optional live web search
        web_data = _web_search(subtask)
        if web_data:
            thoughts.append(f"🌐 Web search results found for: {subtask}")

        # 3. LLM synthesis
        full_context = past_context
        if web_data:
            full_context += f"\n\nLive Web Data:\n{web_data}"

        response = llm.invoke([
            SystemMessage(content="You are a thorough, accurate research analyst."),
            HumanMessage(content=RESEARCH_PROMPT.format(
                subtask=subtask,
                task=task,
                past_research=full_context,
                critic_feedback=critic_feedback,
            ))
        ])

        chunk = f"## {subtask}\n\n{response.content.strip()}"
        all_data.append(chunk)

        # 4. Persist to vector store
        store_research(session_id, task, chunk)

    return {
        "research_data": all_data,
        "agent_thoughts": thoughts,
        "status": "research_done",
    }
