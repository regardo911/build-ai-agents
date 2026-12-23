# Chapter 8: the same three roles in CrewAI. Run it in its own crew-venv.
from crewai import LLM, Agent, Crew, Task
from crewai_tools import TavilySearchTool
from dotenv import load_dotenv

load_dotenv()

llm = LLM(model="openai/gpt-6-luna", reasoning_effort="low")

researcher = Agent(
    role="Research Analyst",
    goal="Find comprehensive, accurate information",
    backstory="You are a meticulous researcher who "
              "leaves no stone unturned.",
    tools=[TavilySearchTool()],
    llm=llm,
)

writer = Agent(
    role="Content Writer",
    goal="Write clear, engaging, actionable reports",
    backstory="You turn raw research into polished "
              "prose that people actually want to read.",
    llm=llm,
)

reviewer = Agent(
    role="Quality Reviewer",
    goal="Ensure accuracy and completeness",
    backstory="You catch every error and weak argument "
              "others miss.",
    llm=llm,
)

research_task = Task(
    description="Research {topic}. Run 3 to 5 searches. "
                "Only use URLs that came back from your "
                "searches. If the searches do not answer "
                "the topic, say so.",
    expected_output="Organized findings with a source URL "
                    "next to every fact.",
    agent=researcher,
)
writing_task = Task(
    description="Write a polished report based on "
                "the research.",
    expected_output="A clear report in markdown that keeps "
                    "the source URLs and adds no others.",
    agent=writer,
)
review_task = Task(
    description="Check the report against the research and "
                "fix every error you find. Remove any URL "
                "that is not in the research.",
    expected_output="The final corrected report in markdown.",
    agent=reviewer,
    context=[research_task, writing_task],
    output_file="crew_report.md",
)

crew = Crew(
    agents=[researcher, writer, reviewer],
    tasks=[research_task, writing_task, review_task],
    verbose=True,
)

if __name__ == "__main__":
    topic = input("What should the crew research? ")
    result = crew.kickoff(inputs={"topic": topic})
    print(result.raw)
