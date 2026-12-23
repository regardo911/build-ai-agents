# Chapter 5: put it online

Your Chapter 4 agent gets a web page: a box for the topic, a button, and the report on the screen.

## Try it at home first

From the main folder, with `(venv)` showing:

```
cd chapters/05-put-it-online
uvicorn server:app --reload
```

Open `http://localhost:8000`, type a topic and click Research.

Each visitor gets 10 requests an hour. To see the limit work for free, open this address and keep refreshing:

```
http://localhost:8000/research?topic=
```

It says "Please enter a topic between 1 and 500 characters." until your 10 requests are used up. The next one gets a 429 error, and the page shows `{"detail":"10 per 1 hour"}`.

Press Ctrl+C in the terminal to stop the server. A restart sets the count back to zero.

## Put it online

Copy this folder out of the repo and rename the copy `research-agent`. (If you built that folder with the book, use yours.) Then follow Chapter 5, Step 3. It has two ways to send the folder to Railway. Your two keys go under Variables there, and the `.gitignore` in the folder keeps `.env` and your reports out of Git.

Open the new address on your phone and type a topic. When a report comes back, you're online.

To run the copy at home as well, keep `(venv)` on and put your `.env` in the copy too. It can't find the one in this repo.

Make the page yours in `server.py`: the title and the text are in `home()`, and the limit is the line `@limiter.limit("10/hour")`.

## n8n: three files, pick one

| Import | What you get |
|---|---|
| `n8n-form-agent.json` | a page with a box for the topic. Start with this one |
| `n8n-webhook-agent.json` | an address other apps can call. The report comes back as JSON |
| `n8n-webhook-page.json`, with `index.html` | your own web page in front of the agent |

Each file has its steps in a note on the canvas. The form's **Production URL** is the page you share. After every change, click **Publish** again.

The two webhook files share one address, `/webhook/research`, so publish only one of them. For your own page, open `index.html` in a text editor and put your n8n address where it says `https://your-n8n-url`.

If n8n runs on your own computer, its addresses start with `http://localhost:5678` and work only there. Step 3 of the chapter's n8n part shows two places to host it.
