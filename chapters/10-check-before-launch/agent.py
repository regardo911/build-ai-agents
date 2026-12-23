# Chapter 10: the Chapter 7 agent with a separate memory for each client.
import re
from datetime import date

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelCallLimitMiddleware,
    ToolCallLimitMiddleware,
    ToolRetryMiddleware,
)
from langchain_core.callbacks import get_usage_metadata_callback
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from pydantic import BaseModel

from email_tool import send_email
from memory import recall_memory, save_to_memory

load_dotenv()

TOKEN_ALERT = 100_000


class ResearchReport(BaseModel):
    title: str
    summary: str
    key_findings: list[str]
    sources: list[str]
    confidence: str


class WebSearch(TavilySearch):
    """Tavily returns errors as text. Raise them, so retries work."""

    def _run(self, *args, **kwargs):
        result = super()._run(*args, **kwargs)
        if "error" in result:
            raise RuntimeError(f"Search failed: {result['error']}")
        return result


search_tool = WebSearch(max_results=5, search_depth="basic")

llm = ChatOpenAI(
    model="gpt-6-luna",
    reasoning_effort="low",
    timeout=60,
    max_retries=2,
)

agent = create_agent(
    llm,
    tools=[search_tool, send_email],
    system_prompt="You are a thorough research assistant. "
                  "When given a topic, run 3 to 5 searches "
                  "for relevant information, then produce "
                  "a report. List a source URL for every "
                  "key finding. Only list URLs that came "
                  "back from your searches. If you cannot "
                  "find the information after 3 search "
                  "attempts, summarize what you did find and "
                  "clearly state what you could not find. If "
                  "the user asks what they researched before, "
                  "do not search. Answer from the past "
                  "research they give you. Send an email "
                  "only when the user asks you to.",
    response_format=ResearchReport,
    middleware=[
        # Stop politely after 10 trips to the model
        ModelCallLimitMiddleware(run_limit=10, exit_behavior="end"),
        # Block the 9th search and tell the model why
        ToolCallLimitMiddleware(tool_name="tavily_search", run_limit=8),
        # Try a failed search 3 more times: wait 1s, 2s, 4s
        ToolRetryMiddleware(tools=["tavily_search"], max_retries=3,
                            initial_delay=1.0, backoff_factor=2.0),
    ],
)


def format_report(report):
    """Turn the validated fields into readable markdown."""
    findings = "\n".join(f"- {x}" for x in report.key_findings)
    sources = "\n".join(f"- {x}" for x in report.sources)
    return (
        f"# {report.title}\n\n{report.summary}\n\n"
        f"## Key Findings\n{findings}\n\n"
        f"## Sources\n{sources}\n\n"
        f"Confidence: {report.confidence}\n"
    )


def show_steps(messages):
    """Print every decision the agent made."""
    for msg in messages:
        for call in getattr(msg, "tool_calls", []):
            print(f"[call] {call['name']} {call['args']}")
        if msg.text:
            print(f"[{msg.type}] {msg.text[:200]}")


def research(topic, trace=False, client_id="me"):
    """Run the hardened research agent on a topic."""
    topic = topic.strip()
    if not topic:
        return "Please enter a topic."

    prompt = f"Today is {date.today():%B %d, %Y}. Research this topic: {topic}"
    past_research = recall_memory(topic, client_id=client_id)
    if past_research:
        print("Found past research in memory")
        prompt += (
            f"\n\nYour own past research, from memory:\n"
            f"{past_research}\n\n"
            f"If I am asking what I researched before, answer from "
            f"this and do not search. Otherwise use it as extra "
            f"context and still search for new information."
        )
    try:
        with get_usage_metadata_callback() as usage:
            result = agent.invoke(
                {"messages": [{"role": "user", "content": prompt}]}
            )
    except Exception as error:
        print(f"Run failed: {type(error).__name__}: {error}")
        return "The research service is unavailable right now. Please try again in a few minutes."

    if trace:
        show_steps(result["messages"])

    tokens = sum(u["total_tokens"] for u in usage.usage_metadata.values())
    print(f"Tokens used: {tokens}")
    if tokens > TOKEN_ALERT:
        print("WARNING: high token usage")

    report = result.get("structured_response")
    if report is None:
        # The run hit its limit before the report was ready
        return "I could not complete this research within the limits. Try a narrower topic."

    text = format_report(report)
    name = re.sub(r"[^a-z0-9]+", "_", topic.lower())[:30].strip("_")
    with open(f"{name or 'untitled'}_report.md", "w", encoding="utf-8") as f:
        f.write(text)
    save_to_memory(topic, text, client_id=client_id)
    return text


if __name__ == "__main__":
    print(research(input("What would you like to research? "), trace=True))
