# Chapter 11: build your portfolio

Weeks 2 to 4 of the 90-day plan: two agents ready to run, and one you write.

## Week 2: a support agent

`support-agent/` answers customers from a company's FAQ. The bike shop in it is made up, so replace it with your own company: write your questions and answers in `faq.csv`, and change `COMPANY` and `SUPPORT_EMAIL` near the top of `agent.py`.

The search runs without a key:

```
cd chapters/11-build-your-portfolio/support-agent
python faq.py
```

Type a customer's question. You get the three closest entries from your file. If the right one isn't there, reword it in `faq.csv` and run it again.

Then talk to the agent. It needs only your OpenAI key:

```
python agent.py
```

Ask it something from your FAQ: the answer should match your file. Then ask something the file doesn't cover. The agent should send you to your support address.

For the web page, run `uvicorn server:app --reload` and open `http://localhost:8000`. A cookie keeps each visitor's conversation apart.

In n8n, both workflows use the Chroma server from Chapter 7 (on n8n Cloud, put in Pinecone nodes). Each canvas has its steps in a note.

1. Import `n8n-load-faq.json` first. On its form, upload your version of `support-agent/faq.csv`. A new upload replaces the old FAQ.
2. Import `n8n-support-agent.json`. Put your company name and your support email into the System Message. The **Chat URL** is the page for your customers.

## Week 3: a scheduling agent

Start with the [Scheduling Agent prompt](../../prompts/README.md#scheduling-agent), Template 4 in Appendix B. In a copy of Chapter 7's `agent.py`, add `check_calendar` and `book_appointment` for the client's calendar, the way the chapter shows. In n8n, connect a calendar node to the agent.

## Week 4: the team online

`team-server/` is the Chapter 8 team behind the Chapter 5 page. Start it from that folder with `uvicorn server:app --reload`. Three agents work on each report, so it takes longer than one agent's. The page shows the report without the review.

Make it one specific report, like a weekly market summary or a competitor analysis: change the prompts in its `pipeline.py`. In n8n, publish the team workflow from Chapter 8.

## Send them to Railway

Each folder goes online the way Chapter 5 shows. Copy it out of this repo, add it as a new service in the Railway project you have, and put the keys under Variables. With GitHub, each copy gets its own repository.

`support-agent` needs your OpenAI key and a volume at `/app/chroma_data`, so it keeps its memory. `team-server` needs both keys.
