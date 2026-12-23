# Chapter 4: asks for a topic, searches the web, saves a report.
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

# The brain - low reasoning effort keeps each run
# quick and cheap
llm = ChatOpenAI(model="gpt-6-luna", reasoning_effort="low")

# The agent itself - it can reason and use tools
# in a loop
agent = create_agent(
    llm,
    tools=[search_tool],
    system_prompt="You are a thorough research assistant. "
                  "When given a topic, run 3 to 5 searches "
                  "for relevant information, then produce "
                  "a well-organized summary report with key "
                  "findings, sources, and actionable insights. "
                  "Only list URLs that came back from your "
                  "searches. If the searches do not answer the "
                  "topic, say so and list no sources."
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
