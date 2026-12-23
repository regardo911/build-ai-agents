# Chapter 7: add memory and email

The agent keeps every report it writes and looks there before it searches the web. On your own computer it can also email a report, once you say yes.

![One run of agent.py. You type a topic, and recall_memory looks for related reports in chroma_data. Nothing related: the agent searches the web. Related report, new topic: it reads the old report, then searches for new information. Question about old work: it answers from the old report, no search. The report is saved twice, as a file and in memory.](../../docs/images/memory.png)

## Three topics, one after the other

```
cd chapters/07-add-memory-and-email
python agent.py
```

Run it once for each of these:

1. `LangChain framework overview`
2. `best Python frameworks for AI agents`
3. `What did I research about LangChain?`

The second run prints this line before the report:

```
Found past research in memory
```

The first run also downloads a small model, about 80 MB. That happens once. The memory is the folder `chroma_data`, in the folder you run from. When you move the agent, take it along.

## Email a report to yourself

1. Turn on 2-Step Verification in your Google account, then create an app password at `myaccount.google.com/apppasswords`.
2. In `.env`, fill in `EMAIL_FROM` with your Gmail address and `EMAIL_PASSWORD` with that app password.
3. Run `python agent.py` and end your topic with "and email the report to" and your own address.

The agent shows you the address, the subject and the first 500 characters, then asks `Send this email? (y/n)`. Type `y` and it goes out. Type `n` and the agent drops it.

## Put the memory online

Use the files in `server/` for Railway. A web page has nobody to type `y`, so that agent has the memory and leaves the email out.

Copy them over the ones in your `research-agent` folder from Chapter 5. Your keys are on Railway already. Add a volume to the service with the mount path `/app/chroma_data`, and deploy again. Without the volume, every deploy wipes the memory.

Everyone who uses one copy shares its memory. For a second client, deploy a second copy, with the keys and a volume of its own.

## n8n

The memory is a Chroma server. Start it with Docker Desktop open:

```
docker run -d --name chroma -p 8001:8000 -v chroma_data:/data chromadb/chroma
```

You run that once. After you restart your computer, `docker start chroma` brings it back.

Then import `n8n-memory-agent.json` and follow the note on its canvas. The Chroma credential needs two settings: Base URL `http://host.docker.internal:8001` and Authentication None.

Publish it and submit the three topics from the top of this page. In the Executions tab, the third run should show Past Research and no Tavily search.

Send Email is switched off in this file. The canvas note says how to switch it on, and the chapter has the SMTP values. From then on it sends without asking you, unless you add the chapter's Human review step.

On n8n Cloud or Railway, n8n can't reach a server on your computer. Replace the two Chroma nodes with Pinecone nodes there, as the chapter shows.
