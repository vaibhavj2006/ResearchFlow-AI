"""
CLI Runner — test the agent pipeline directly from terminal.
Usage: python run.py "research topic here"
"""
import sys
import argparse
from graph import run_agent
from utils.pdf_export import export_pdf


def main():
    parser = argparse.ArgumentParser(description="AI Research Agent CLI")
    parser.add_argument("task", nargs="?", default=None, help="Research task")
    parser.add_argument("--iterations", "-i", type=int, default=3, help="Max iterations (default: 3)")
    parser.add_argument("--pdf", action="store_true", help="Export PDF report")
    args = parser.parse_args()

    task = args.task
    if not task:
        task = input("Enter research task: ").strip()
        if not task:
            print("No task provided. Exiting.")
            sys.exit(1)

    state = run_agent(task, max_iterations=args.iterations)

    print("\n" + "="*60)
    print("FINAL REPORT")
    print("="*60)
    print(state["final_report"])
    print(f"\n✅ Quality Score: {state['critic_score']:.2f}/1.00")
    print(f"🔄 Iterations: {state['iteration']}")

    if args.pdf:
        path = export_pdf(
            task=task,
            report=state["final_report"],
            critic_score=state["critic_score"],
            iterations=state["iteration"],
        )
        print(f"\n📄 PDF saved: {path}")


if __name__ == "__main__":
    main()
