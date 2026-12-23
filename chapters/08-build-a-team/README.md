# Chapter 8: build a team

A researcher collects the facts. A writer turns them into a report. A reviewer checks it, and can send it back to the writer twice.

![The loop in pipeline.py and n8n-team.json. The researcher puts a source next to each fact. The writer turns the facts into a report. The reviewer replies APPROVED, and the report is finished, or lists the problems, and the draft goes back to the writer. After 2 rewrites the loop stops. Read the review before you send the report.](../../docs/images/team-loop.png)

## Python

```
cd chapters/08-build-a-team
python pipeline.py
```

Type a topic. The team saves its report as `team_report.md`. In the book, the run ends like this:

```
Revisions: 1
Final review: APPROVED
```

If the last line lists problems instead, the team ran out of rounds. It shows the first 300 characters of them. Check the report before you send it.

Is the team better than one agent? In the Chapter 7 folder, run `python agent.py` on the same topic and open the two reports side by side. Count the claims that have their own source next to them.

For your own kind of work, change the three prompts in `pipeline.py`.

## CrewAI, if it's on your card

CrewAI gets its own environment, so its packages can't clash with the ones you have. Go to the main folder (`cd ../..`) and make it there, next to `venv`:

```
python3.13 -m venv crew-venv
source crew-venv/bin/activate
pip install "crewai[tools]" tavily-python python-dotenv
```

On Windows:

```
py -3.13 -m venv crew-venv
crew-venv\Scripts\activate
pip install "crewai[tools]" tavily-python python-dotenv
```

Then run the crew:

```
cd chapters/08-build-a-team
python crew.py
```

It prints every step. If it asks `View trace? [y/N]` at the end, press Enter. The report is in `crew_report.md`. This reviewer fixes the text itself, so there's no loop.

To go back to the other agents, run `source venv/bin/activate` in the main folder (`venv\Scripts\activate` on Windows).

## n8n

Import `n8n-team.json`, follow the note on its canvas, and submit a topic on the form. Don't rename Researcher, Writer or Reviewer: the workflow looks them up by name.

The last page shows the report. The review is in the Executions tab: open the run and click Reviewer.
