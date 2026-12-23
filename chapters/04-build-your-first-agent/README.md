# Chapter 4: build your first agent

You type a topic. The agent searches the web, reads what comes back and writes you a report.

## Python

Do the setup in the [main README](../../README.md#start-here) first. Then, from the main folder:

```
cd chapters/04-build-your-first-agent
python agent.py
```

Pick a topic you know well, so you can judge the report. This is the run printed in the book:

```
What would you like to research? AI agent business opportunities
Searching: AI agent market forecast vertical AI agents
Searching: AI agents enterprise adoption ROI survey
Searching: AI agent startups business models customer service

Report saved to ai_agent_business_opportunitie_report.md

--- Report Preview ---

# AI Agent Business Opportunities
...
```

It worked when you can open a report on your own topic. The file is named after your topic, cut at 30 characters, and it's saved in the folder you run from.

`agent_improved.py` has the chapter's five quick wins: a news search, a fixed report layout, a review of its own report, a search plan and a confidence note. Rename your first report, run `python agent_improved.py` on the same topic, and compare. Both programs save under the same name.

For a different kind of report, change `system_prompt` in `agent.py`. Appendix B's [Research Agent prompt](../../prompts/README.md#research-agent) is a good start.

## n8n

1. Import `n8n-chat-agent.json`: empty workflow, three-dot menu, **Import JSON**.
2. Follow the note on the canvas. You pick your OpenAI and Tavily credentials there. If your n8n doesn't have Tavily yet, click that node and choose **Install**.
3. Click **Open chat**, type a topic and press Enter. The report comes back in the chat.

## If the first run fails

- `ModuleNotFoundError`: `(venv)` isn't on. Go to the main folder and run the activate line again.
- An error that names `OPENAI_API_KEY` or `TAVILY_API_KEY`: that line is missing from the `.env` file in the main folder.
- A rate limit on your very first run: your OpenAI balance is probably empty.

Still stuck? Try the keys one at a time, in this folder:

```
python -c "from agent import llm; print(llm.invoke('Say hi').text)"
python -c "from agent import search_tool as s; print(s.invoke('coffee'))"
```

The first line uses your OpenAI key and the second your Tavily key. Fix the one that prints an error.
