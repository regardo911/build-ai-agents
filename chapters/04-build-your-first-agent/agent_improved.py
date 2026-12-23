# Chapter 4: agent.py with the chapter's five quick wins built in.
import re
from datetime import date

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch

load_dotenv()

# The search tool - this is what gives your agent
# the ability to find information on the web
search_tool = TavilySearch(max_results=5, search_depth="basic")

news_tool = TavilySearch(
    max_results=5,
    search_depth="basic",
    topic="news",
    name="news_search",
    description="Search recent news articles. Use this for "
                "events from the last few weeks.",
)

# The brain - low reasoning effort keeps each run
# quick and cheap
llm = ChatOpenAI(model="gpt-6-luna", reasoning_effort="low")

SEARCH_PLAN = (
    "First search for an overview of the topic. Then search for "
    "recent news and developments. Then search for expert opinions "
    "or analysis. Use at least 3 different search queries. "
)
REPORT_FORMAT = (
    "Format the report with: 1) Executive Summary (3 sentences), "
    "2) Key Findings (bullet points), 3) Sources (numbered list), "
    "4) Recommended Next Steps. "
)
CONFIDENCE_NOTE = (
    "At the end of the report, add a 'Confidence & Limitations' "
    "section noting which claims are well-supported by multiple "
    "sources and which are based on a single source."
)

# The agent itself - it can reason and use tools
# in a loop
agent = create_agent(
    llm,
    tools=[search_tool, news_tool],
    system_prompt="You are a thorough research assistant. "
                  "When given a topic, run 3 to 5 searches "
                  "for relevant information, then produce "
                  "a well-organized summary report with key "
                  "findings, sources, and actionable insights. "
                  "Only list URLs that came back from your "
                  "searches. If the searches do not answer the "
                  "topic, say so and list no sources. "
                  + SEARCH_PLAN + REPORT_FORMAT + CONFIDENCE_NOTE,
)


def research(topic):
    """Run the research agent on a given topic."""
    # The model does not know today's date, so tell it
    prompt = (
        f"Today is {date.today():%B %d, %Y}. "
        f"Research this topic thoroughly and produce "
        f"a detailed report: {topic}"
    )
    request = {"messages": [{"role": "user", "content": prompt}]}

    # Stream the run so you can watch each search happen
    for state in agent.stream(request, stream_mode="values"):
        last = state["messages"][-1]
        for call in getattr(last, "tool_calls", []):
            print(f"Searching: {call['args'].get('query')}")

    # Get the final message (the agent's report)
    final_message = state["messages"][-1].text

    # Second pass: the agent reviews its own report
    review = agent.invoke({
        "messages": state["messages"] + [{
            "role": "user",
            "content": "Review your report. Are there any gaps "
                       "in the research? If yes, do one more "
                       "search to fill the gap and update "
                       "the report. Reply with the full "
                       "updated report only.",
        }]
    })
    final_message = review["messages"][-1].text

    # Save to a file
    name = re.sub(r"[^a-z0-9]+", "_", topic.lower())[:30].strip("_")
    filename = f"{name or 'untitled'}_report.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# Research Report: {topic}\n\n")
        f.write(final_message)

    print(f"\nReport saved to {filename}")
    print("\n--- Report Preview ---\n")
    print(final_message[:500] + "...")

    return final_message


if __name__ == "__main__":
    topic = input("What would you like to research? ")
    research(topic)
