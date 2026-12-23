# Contributing

Something fails, or differs from the book? Open an issue with the chapter, the command you ran and what it printed. Take your keys out of the text first.

Sending a change? These run with no keys:

    pip install -r requirements.txt pytest ruff
    python -m pytest tests
    ruff check .

Some files appear in several chapter folders, so each folder works on its own. Change one copy of a `.py` file and the tests name the others. Three files differ from copy to copy, so change those by hand: `email_tool.py` (Chapters 7 and 10), Chapter 7's `agent.py` (also in `server/` and Chapter 10) and Chapter 5's `server.py` (also in `team-server/`).
