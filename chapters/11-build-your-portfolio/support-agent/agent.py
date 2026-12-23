# Chapter 11, week 2: answers customers from your company's FAQ.
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain_openai import ChatOpenAI

from faq import search_faq
from memory import memory, recall_memory, save_to_memory

load_dotenv()

# Change these two lines
COMPANY = "Example Bike Shop"
SUPPORT_EMAIL = "help@example.com"

llm = ChatOpenAI(
    model="gpt-6-luna",
    reasoning_effort="low",
    timeout=60,
    max_retries=2,
)

# Template 2 from the back of the book, without the refund
# rules. This agent has no refund tool, so it can't promise one.
agent = create_agent(
    llm,
    tools=[search_faq],
    system_prompt=f"""You are a customer support agent for {COMPANY}.
Your knowledge base is the FAQ. Search it before you answer.

Rules:
- Only answer questions using information from the
  knowledge base. If the answer isn't there, say:
  "I don't have that information. Let me connect you
  with our team at {SUPPORT_EMAIL}."
- Never invent features, policies, or capabilities
- Use a friendly, professional tone
- Keep answers short

Send the customer to {SUPPORT_EMAIL} right away for:
- Legal threats or complaints
- Safety issues
- Angry or distressed customers (after 2 attempts
  to resolve)
""",
    middleware=[ModelCallLimitMiddleware(run_limit=6, exit_behavior="error")],
)

# The conversation so far, one list per customer
chats = {}


def last_questions(customer, n=3):
    """The newest things this customer asked, on any topic."""
    saved = memory.get(where={"client_id": customer})
    # the ids hold the date and time, so they sort by age
    newest = sorted(zip(saved["ids"], saved["documents"]))[-n:]
    return "\n\n".join(text for _, text in newest)


def answer(question, customer="me"):
    """Answer one customer. Each customer has separate memories."""
    question = question.strip()
    if not question:
        return "Please type a question."

    chat = chats.get(customer, [])
    prompt = question
    if not chat:
        # a new conversation: look up what they asked before
        past = (recall_memory(question, client_id=customer)
                or last_questions(customer))
        if past:
            prompt += (
                "\n\nWhat this customer asked in the past, "
                f"from memory:\n{past}"
            )
    try:
        result = agent.invoke(
            {"messages": chat + [{"role": "user", "content": prompt}]}
        )
    except Exception as error:
        print(f"Run failed: {type(error).__name__}: {error}")
        return (
            "I'm having a temporary problem. Please try again in a "
            f"few minutes, or write to {SUPPORT_EMAIL}."
        )

    reply = result["messages"][-1].text
    chats[customer] = (chat + [
        {"role": "user", "content": question},
        {"role": "assistant", "content": reply},
    ])[-10:]
    save_to_memory(question, reply, client_id=customer)
    return reply


if __name__ == "__main__":
    print(f"{COMPANY} support. Press Enter on an empty line to stop.")
    while question := input("\nYou: ").strip():
        print(f"\nAgent: {answer(question)}")
