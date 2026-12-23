# Build AI Agents

**Build your own AI agents. Copy the code from here, in Python or as n8n files: a research agent that searches the web and writes the report, the same agent with a memory, and a team of three.**

Companion to the book *Build AI Agents*, from [youcanbuildthings.com](https://youcanbuildthings.com).

An *agent* is a program that asks an AI model what to do next, does it, and repeats until the job is finished (Chapter 2). There is one folder for each chapter from Chapter 3 on. The agents come in two forms: *Python*, which you run in a terminal, and an *n8n workflow*, the same agent as boxes on a screen with no code to write. Pick your line below.

> Educational material, not business, legal or financial advice. [Read the disclaimer](DISCLAIMER.md).

![A terminal panel with three runs from the book: one agent saves a report, the same agent finds past research in memory, and a team of three ends with Final review: APPROVED. Below it, what is in each chapter folder.](docs/images/hero.png)

## Start here

### "I write Python. I want to see an agent run."

1. Click the green **Code** button, then **Download ZIP**, and unzip it. With git: `git clone https://github.com/regardo911/build-ai-agents.git`.
2. You need Python 3.13, from python.org. Open a terminal in the unzipped folder (type `cd` and a space, drag the folder onto the terminal window, press Enter) and run these four lines:

   ```
   python3.13 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   ```

   On Windows, in Command Prompt:

   ```
   py -3.13 -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env
   ```

3. Open `.env` and put in your two keys: `open -e .env` on a Mac, `notepad .env` on Windows. Chapter 4 shows where to get them.
4. Start the agent and type any topic:

   ```
   cd chapters/04-build-your-first-agent
   python agent.py
   ```

   You see each search, and the report is saved in that folder.

Every chapter folder reads the same `.env`, so you do this once. The commands on the chapter pages start from the main folder. `cd ../..` takes you back there from a chapter folder, `cd ../../..` from a folder inside one. In a new terminal window, run the activate line again, in the main folder.

### "I don't write code. I use n8n."

1. Start n8n and get your two keys. Chapter 4 shows both.
2. Open [`chapters/04-build-your-first-agent/n8n-chat-agent.json`](chapters/04-build-your-first-agent/n8n-chat-agent.json) here on GitHub and click the download icon above the file.
3. In n8n, start an empty workflow, open its three-dot menu, and click **Import JSON**.
4. Follow the note on the canvas: add your OpenAI and Tavily keys (n8n calls them credentials), then click **Open chat** and type a topic.

The files for the next chapters import the same way.

### "My agent works. I want it online."

Copy the folder [`chapters/05-put-it-online`](chapters/05-put-it-online/README.md) out of this repo, rename the copy `research-agent`, and follow Chapter 5 from Step 3. On n8n, import [`n8n-form-agent.json`](chapters/05-put-it-online/n8n-form-agent.json), pick your two credentials and click **Publish**. The folder's page says where to host n8n.

### "I finished the book and just want the files."

The table below.

## Where each file goes

| Chapter | File here | Where it goes |
|---|---|---|
| 4 | [`agent.py`](chapters/04-build-your-first-agent/agent.py), or [`agent_improved.py`](chapters/04-build-your-first-agent/agent_improved.py) with the chapter's five quick wins | your `research-agent` folder, named `agent.py` |
| 5 | [`server.py`](chapters/05-put-it-online/server.py), `requirements.txt`, `Procfile`, `runtime.txt`, `.gitignore` | next to `agent.py` |
| 6 | [`agent.py`](chapters/06-make-it-reliable/agent.py) | over the Chapter 4 `agent.py` |
| 6 | [`helpers.py`](chapters/06-make-it-reliable/helpers.py) | next to the tools you write yourself |
| 7 | [`agent.py`](chapters/07-add-memory-and-email/agent.py), `memory.py`, `email_tool.py` | over the Chapter 6 `agent.py`, on your own computer |
| 7 | [`server/`](chapters/07-add-memory-and-email/server) | the folder Railway runs |
| 8 | [`pipeline.py`](chapters/08-build-a-team/pipeline.py) | next to your `agent.py` |
| 8 | [`crew.py`](chapters/08-build-a-team/crew.py) | the same place, run from `crew-venv` |
| 9 | [`service-proposal.txt`](chapters/09-write-your-proposal/service-proposal.txt), [`messages-to-send.md`](chapters/09-write-your-proposal/messages-to-send.md) | your own documents and email |
| 10 | [`agent.py`](chapters/10-check-before-launch/agent.py), `memory.py`, `email_tool.py`, and the checks `test_tool.py`, `test_clients.py` | over the Chapter 7 files, before a client uses the agent |
| 10 | [`pre-launch-checklist.md`](chapters/10-check-before-launch/pre-launch-checklist.md) | a printout for each client |
| 11 | [`support-agent/`](chapters/11-build-your-portfolio/support-agent), [`team-server/`](chapters/11-build-your-portfolio/team-server) | a folder and a Railway service each |
| 4 to 8, 11 | the `n8n-*.json` files | an empty n8n workflow, three-dot menu, **Import JSON** |
| Appendix B | [`prompts/README.md`](prompts/README.md) | `system_prompt` in Python, System Message in n8n |

## Chapter map

| Chapter | What you build | What you run or fill in | It worked when |
|---|---|---|---|
| [3](chapters/03-pick-your-stack/README.md) | your Stack Decision Card | the card | every line but "Deploy to" has an answer |
| [4](chapters/04-build-your-first-agent/README.md) | an agent that searches the web and writes a report | `python agent.py` or `n8n-chat-agent.json` | you have a report on your own topic |
| [5](chapters/05-put-it-online/README.md) | the agent on a web page | `uvicorn server:app --reload`, then Railway, or publish `n8n-form-agent.json` | your phone opens the public address and gets a report |
| [6](chapters/06-make-it-reliable/README.md) | the same agent with limits, retries and a fixed format | `python agent.py` with `xkfjghqwert` | a short report says nothing was found |
| [7](chapters/07-add-memory-and-email/README.md) | memory, then email | `python agent.py` twice, on related topics | it prints `Found past research in memory` |
| [8](chapters/08-build-a-team/README.md) | a researcher, a writer and a reviewer | `python pipeline.py` | the last line is `Final review: APPROVED`, or names the problems left |
| [9](chapters/09-write-your-proposal/README.md) | a one-page proposal | `service-proposal.txt` | no bracket is left |
| [10](chapters/10-check-before-launch/README.md) | the checks before a client uses it | `python test_tool.py`, `python test_clients.py`, the checklist | one refusal, one PASS, 11 ticks |
| [11](chapters/11-build-your-portfolio/README.md) | a support agent, and the team online | `support-agent/`, `team-server/` | it answers from your own FAQ |

Chapters 1 and 2 are reading only.

## How it fits together

`agent.py` is one loop: the model picks a search, reads the result and decides if it needs another. Chapters 5 to 7 build around that loop. Chapter 8 splits the work between three agents, and one of them can send the draft back.

## What it needs

- Python 3.13, or n8n (the Cloud trial, or Docker Desktop on your own computer)
- an OpenAI key and a free Tavily key (Chapter 4 has the costs and the spending limit)
- for memory and the FAQ in n8n: a Chroma server in Docker, or Pinecone on n8n Cloud (Chapter 7)
- a Gmail app password, if you use the Python email tool or n8n's Send Email node (Chapter 7)

The versions in `requirements.txt` are the ones these files were run with. The n8n files were made with n8n 3.7.4.

## License

MIT, © youcanbuildthings.com. See [LICENSE](LICENSE).

[BOOK-FIXES.md](BOOK-FIXES.md) has the two places where these files differ from the printed code. Something broken? [CONTRIBUTING.md](CONTRIBUTING.md) says what to send.

Educational material only: check a report and its sources before you rely on it.
