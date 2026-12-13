import os
import json
import argparse
import uuid
from langchain_core.runnables import RunnableConfig
from langgraph.types import Command

from src.graph import app_graph

def ensure_samples_dir():
    os.makedirs("samples", exist_ok=True)

def run_agent(role: str, location: str, thread_id: str = None):
    ensure_samples_dir()
    if not thread_id:
        thread_id = f"cli_{uuid.uuid4().hex[:8]}"

    config: RunnableConfig = {"configurable": {"thread_id": thread_id}}

    print(f"\n==========================================")
    print(f"🚀 Starting Talent Market Scout Agent")
    print(f"Role: {role} | Location: {location}")
    print(f"Thread: {thread_id}")
    print(f"==========================================")

    initial_state = {
        "raw_input_text": f"{role}, {location}",
        "request": {"role": role, "location": location}
    }

    # Run the graph
    events = app_graph.stream(initial_state, config, stream_mode="values")
    try:
        for event in events:
            pass
    except Exception as e:
        print(f"[ERROR] Graph execution encountered error: {e}")

    # Check state after run / interrupt
    state_snapshot = app_graph.get_state(config)

    # Loop through interrupts (Ambiguity check, Search Plan approval)
    while state_snapshot.next:
        print("\n⏸️ [AGENT PAUSED] Human input required:")
        tasks = state_snapshot.tasks
        for task in tasks:
            if task.interrupts:
                for intr in task.interrupts:
                    q = intr.value.get("question", "Input required")
                    print(f"\n👉 {q}")

                    # If ambiguity questions
                    if intr.value.get("details"):
                        for d in intr.value.get("details", []):
                            print(f"   • {d}")

                    # If search plan approval
                    if intr.value.get("plan"):
                        p = intr.value.get("plan")
                        print(f"   • Search Titles: {', '.join(p.get('title_variants', []))}")
                        print(f"   • Location: {p.get('location')}")
                        print(f"   • Max Age: {p.get('max_days_old')} days")
                        print(f"   • Target Postings: {p.get('target_postings')}")

        user_answer = input("\nEnter your response (e.g. clarification, or 'yes' to approve): ").strip()
        print(f"\n▶️ Resuming graph with input: '{user_answer}'...")

        # Resume using LangGraph Command
        resumed_stream = app_graph.stream(Command(resume=user_answer), config, stream_mode="values")
        for event in resumed_stream:
            pass

        state_snapshot = app_graph.get_state(config)

    # Final output retrieval
    final_values = state_snapshot.values
    brief_json = final_values.get("final_brief_json", {})
    brief_md = final_values.get("final_brief_markdown", "")

    if brief_md:
        # Save cleanly using sanitized filename
        safe_name = role.replace(" ", "_").replace("/", "_").lower()
        json_path = f"samples/{safe_name}_brief.json"
        md_path = f"samples/{safe_name}_brief.md"

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(brief_json, f, indent=2)

        with open(md_path, "w", encoding="utf-8") as f:
            f.write(brief_md)

        print(f"\n✅ Market Brief generated successfully!")
        print(f"📁 Saved JSON: {json_path}")
        print(f"📁 Saved Markdown: {md_path}")
        print("\n" + "=" * 50)
        print(brief_md)
        print("=" * 50)
    else:
        print("\n[WARN] No final brief was generated. The workflow may not have completed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Talent Market Scout Agent")
    parser.add_argument("--role", type=str, default="Data Analyst", help="Job role")
    parser.add_argument("--location", type=str, default="Bangalore", help="Job location")
    parser.add_argument("--thread", type=str, default=None, help="Thread ID for checkpointer")

    args = parser.parse_args()
    run_agent(role=args.role, location=args.location, thread_id=args.thread)
