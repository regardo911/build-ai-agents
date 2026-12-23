# Chapter 11, week 4: puts the Chapter 8 team on a web page.
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from markdown_it import MarkdownIt
from slowapi import Limiter

from pipeline import pipeline


def client_ip(request: Request) -> str:
    # Railway puts the visitor's address in X-Real-IP
    return request.headers.get("x-real-ip", request.client.host)


limiter = Limiter(key_func=client_ip)

app = FastAPI()
app.state.limiter = limiter

STYLE = "font-family: sans-serif; max-width: 600px; margin: 50px auto; padding: 20px;"


@app.get("/", response_class=HTMLResponse)
def home():
    return f"""
    <html>
    <head><title>Research Agent</title></head>
    <body style="{STYLE}">
        <h1>Research Agent</h1>
        <p>Enter a topic and get a detailed
           research report.</p>
        <form action="/research" method="get">
            <input type="text" name="topic"
                   maxlength="500" required
                   placeholder="What should I research?"
                   style="width: 100%; padding: 10px;
                          font-size: 16px;">
            <br><br>
            <button type="submit"
                    style="padding: 10px 20px;
                           font-size: 16px;">
                Research
            </button>
        </form>
    </body>
    </html>
    """


@app.get("/research", response_class=HTMLResponse)
@limiter.limit("10/hour")
def do_research(request: Request, topic: str = ""):
    topic = topic.strip()
    if not topic or len(topic) > 500:
        return HTMLResponse(
            "Please enter a topic between 1 and 500 characters.",
            status_code=400,
        )
    # Turn the report's Markdown into HTML. "js-default"
    # blocks any HTML or scripts hidden in the text
    report = MarkdownIt("js-default").render(pipeline.invoke({"topic": topic})["draft"])
    return f"""
    <html>
    <head><title>Research Report</title></head>
    <body style="{STYLE}">
        <a href="/">New search</a>
        {report}
    </body>
    </html>
    """
