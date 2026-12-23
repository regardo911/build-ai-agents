# Chapter 11, week 2: puts the support agent on a web page.
from html import escape
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from markdown_it import MarkdownIt
from slowapi import Limiter

from agent import COMPANY, answer


def client_ip(request: Request) -> str:
    # Railway puts the visitor's address in X-Real-IP
    return request.headers.get("x-real-ip", request.client.host)


limiter = Limiter(key_func=client_ip)

app = FastAPI()
app.state.limiter = limiter

STYLE = "font-family: sans-serif; max-width: 600px; margin: 50px auto; padding: 20px;"


def page(content=""):
    return f"""
    <html>
    <head><title>{COMPANY} support</title></head>
    <body style="{STYLE}">
        <h1>{COMPANY} support</h1>
        {content}
        <form action="/ask" method="get">
            <input type="text" name="question"
                   maxlength="500" required
                   placeholder="What would you like to know?"
                   style="width: 100%; padding: 10px;
                          font-size: 16px;">
            <br><br>
            <button type="submit"
                    style="padding: 10px 20px;
                           font-size: 16px;">
                Ask
            </button>
        </form>
    </body>
    </html>
    """


@app.get("/", response_class=HTMLResponse)
def home():
    return page()


@app.get("/ask", response_class=HTMLResponse)
@limiter.limit("30/hour")
def ask(request: Request, question: str = ""):
    question = question.strip()
    if not question or len(question) > 500:
        return HTMLResponse(
            "Please enter a question between 1 and 500 characters.",
            status_code=400,
        )
    # a random id in a cookie, so one visitor never gets
    # another visitor's conversation
    customer = request.cookies.get("customer") or uuid4().hex
    reply = MarkdownIt("js-default").render(answer(question, customer))
    response = HTMLResponse(
        page(f"<p><b>{escape(question)}</b></p>{reply}")
    )
    response.set_cookie(
        "customer", customer, max_age=31_536_000,
        httponly=True, samesite="lax",
    )
    return response
