# Chapter 8: researcher, writer and reviewer in a loop.
from datetime import date
from typing import TypedDict

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from langgraph.graph import END, START, StateGraph

load_dotenv()

MAX_REVISIONS = 2


class ReportState(TypedDict, total=False):
    topic: str
    research: str
    draft: str
    review: str
    revisions: int


# Same model for all three. The jobs differ, so the
# prompts differ - and only the researcher gets tools.
llm = ChatOpenAI(model="gpt-6-luna", reasoning_effort="low")

research_agent = create_agent(
    llm,
    tools=[TavilySearch(max_results=5, search_depth="basic")],
    system_prompt=f"Today is {date.today():%B %d, %Y}. You are a "
                  "researcher. Run 3 to 5 searches, then return "
                  "organized findings. Put the source URL next "
                  "to every fact. Only use URLs that came back "
                  "from your searches. If the searches do not "
                  "answer the topic, say so.",
)


def researcher(state):
    """Gather information on the topic."""
    result = research_agent.invoke(
        {"messages": [{"role": "user", "content": state["topic"]}]}
    )
    return {"research": result["messages"][-1].text, "revisions": 0}


def writer(state):
    """Write the report, or fix it after a review."""
    prompt = (
        "Write a well-structured, engaging report based only on "
        "this research. Keep the source URLs and add no others. "
        f"Make it clear and actionable:\n\n{state['research']}"
    )
    revisions = state["revisions"]
    if state.get("review"):
        revisions += 1
        prompt += (
            f"\n\nYour previous draft:\n{state['draft']}"
            f"\n\nFix every point in this review:\n{state['review']}"
        )
    return {"draft": llm.invoke(prompt).text, "revisions": revisions}


def reviewer(state):
    """Review the draft for accuracy and quality."""
    review = llm.invoke(
        "Review this draft against the original research. List "
        "claims and URLs the research does not support, and "
        "important findings that are missing. If the draft is good enough "
        "to send to a client, reply with only the word APPROVED."
        f"\n\nDraft:\n{state['draft']}"
        f"\n\nResearch:\n{state['research']}"
    )
    return {"review": review.text}


def should_revise(state):
    """Stop when approved, or after MAX_REVISIONS rewrites."""
    if state["review"].strip().startswith("APPROVED"):
        return "end"
    if state["revisions"] >= MAX_REVISIONS:
        return "end"
    return "revise"


workflow = StateGraph(ReportState)
workflow.add_node("researcher", researcher)
workflow.add_node("writer", writer)
workflow.add_node("reviewer", reviewer)
workflow.add_edge(START, "researcher")
workflow.add_edge("researcher", "writer")
workflow.add_edge("writer", "reviewer")
workflow.add_conditional_edges(
    "reviewer", should_revise, {"end": END, "revise": "writer"}
)
pipeline = workflow.compile()

if __name__ == "__main__":
    topic = input("What should the team research? ")
    result = pipeline.invoke({"topic": topic})
    with open("team_report.md", "w", encoding="utf-8") as f:
        f.write(result["draft"])
    print(result["draft"])
    print(f"\nRevisions: {result['revisions']}")
    print(f"Final review: {result['review'][:300]}")
