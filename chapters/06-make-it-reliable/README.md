# Chapter 6: make it reliable

The same agent with limits, retries and a fixed report format, so a strange topic or a failed search doesn't break it.

## Run it twice

```
cd chapters/06-make-it-reliable
python agent.py
```

First type `xkfjghqwert`. You should get a short report that says nothing was found.

Then type a normal topic. Before the report, the agent prints what it did, step by step. The run in the book looks like this:

```
[human] Today is ... Research this topic: heat pumps for a small office
[call] tavily_search {'query': 'small office heat pump sizing ...
[tool] {"query": "small office heat pump sizing ...
[call] tavily_search {'query': 'site:energy.gov commercial heat pumps ...
[tool] {"query": "site:energy.gov commercial heat pumps ...
[ai] {"title":"Heat pumps for a small office: practical decision ...
Tokens used: 11008
```

## What's new in `agent.py`

| When | The agent now |
|---|---|
| it keeps searching | makes at most 8 searches and 10 trips to the model |
| a search fails | tries it 3 more times, after about 1, 2 and 4 seconds |
| it writes the report | fills the same five fields: title, summary, key findings, sources, confidence |
| the model can't be reached | says "The research service is unavailable right now. Please try again in a few minutes." |

To change a limit, edit the `middleware` list in `agent.py`.

If your agent is online already, copy this `agent.py` over the one in your `research-agent` folder and deploy again. `server.py` stays as it is.

`helpers.py` is for tools you write yourself. `call_with_retry` runs a function again when it fails, up to 4 times in all. `parse_json_response` finds the JSON in a model's answer, even with other text around it.

## n8n, in this order

1. Import `n8n-error-handler.json` and click **Publish**. It does nothing until it's published.
2. Import `n8n-hardened-agent.json` and pick your two credentials.
3. Open **Settings** from the three-dot menu, choose Error Handler under **Error workflow**, and save. Now this agent's failed runs go there.
4. Click **Publish**, open the form's **Production URL**, and submit `xkfjghqwert`. The report says nothing was found.

To see the Error Handler work, set Max Iterations to 1 in the AI Agent node, publish, and submit any topic on the same page. The Executions tab of Error Handler shows why the run stopped:

```
Max iterations (1) reached. The agent could not complete the task
within the allowed number of iterations.
```

Set it back to 10 and publish again.
