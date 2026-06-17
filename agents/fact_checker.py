"""
Fact-Checker Agent (5th Agent)
───────────────────────────────
Runs after the Writer. Scans the final report for:
  - Vague or unverifiable claims
  - Internal contradictions
  - Missing caveats on uncertain data
  - Overly confident assertions

Flags issues with severity levels and optionally patches them.
"""
import re
from langchain_core.messages import HumanMessage, SystemMessage
from agents.state import ResearchState
from utils.llm import get_llm

llm = get_llm(temperature=0.1)

FACT_CHECK_PROMPT = """You are a rigorous fact-checker reviewing a research report.

Report to Review:
{report}

Carefully scan for:
1. VAGUE CLAIMS — statements like "studies show", "experts say", "significantly increased" without specifics
2. CONTRADICTIONS — places where the report contradicts itself
3. OVERCONFIDENT ASSERTIONS — predictions or claims stated as certainties
4. UNSUPPORTED STATISTICS — numbers without context or plausible source

For each issue found, format as:
ISSUE: [SHORT_TITLE] | SEVERITY: [HIGH/MEDIUM/LOW] | LOCATION: [quote the problematic phrase, max 10 words] | FIX: [suggested correction]

After listing issues, provide a CORRECTED version of the report with all issues patched.

Format your response as:
=== ISSUES FOUND ===
[list issues here, or "None found." if clean]

=== CORRECTED REPORT ===
[full corrected report here]
"""


def fact_checker_node(state: ResearchState) -> dict:
    """LangGraph node: fact-checks and patches the final report."""
    report = state.get("final_report", "")
    if not report:
        return {"agent_thoughts": ["⚠️ Fact-checker: No report to check."]}

    thought = "🔎 Fact-checker: Scanning report for unsupported claims..."
    print(thought)

    response = llm.invoke([
        SystemMessage(content="You are an exacting fact-checker. Flag vague, unsupported, or contradictory claims."),
        HumanMessage(content=FACT_CHECK_PROMPT.format(report=report[:7000]))
    ])

    text = response.content.strip()

    # Parse issues
    issues_match = re.search(r"=== ISSUES FOUND ===(.*?)=== CORRECTED REPORT ===", text, re.DOTALL)
    corrected_match = re.search(r"=== CORRECTED REPORT ===(.*)", text, re.DOTALL)

    issues_text = issues_match.group(1).strip() if issues_match else ""
    corrected_report = corrected_match.group(1).strip() if corrected_match else report

    # Count issues by severity
    high = len(re.findall(r"SEVERITY: HIGH", issues_text))
    medium = len(re.findall(r"SEVERITY: MEDIUM", issues_text))
    low = len(re.findall(r"SEVERITY: LOW", issues_text))
    total = high + medium + low

    thoughts = [
        thought,
        f"✅ Fact-check complete: {total} issues found ({high} high, {medium} medium, {low} low)",
    ]
    if total > 0:
        thoughts.append(f"🔧 Applied {total} corrections to the report.")

    print(f"  Fact-check: {total} issues ({high}H/{medium}M/{low}L)")

    return {
        "final_report": corrected_report,
        "fact_check_issues": issues_text,
        "fact_check_stats": {"total": total, "high": high, "medium": medium, "low": low},
        "agent_thoughts": thoughts,
        "status": "fact_checked",
    }
