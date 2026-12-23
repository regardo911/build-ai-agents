# Chapter 6: two helpers for the tools you write yourself.
import json
import re
import time


def call_with_retry(func, max_tries=4):
    """Retry a function with exponential backoff."""
    for attempt in range(max_tries):
        try:
            return func()
        except Exception as e:
            if attempt == max_tries - 1:
                raise  # Give up after the last try
            wait = 2 ** attempt  # 1s, 2s, then 4s
            print(f"Attempt {attempt + 1} failed: {e}")
            print(f"Retrying in {wait}s...")
            time.sleep(wait)


def parse_json_response(text):
    """Try to extract JSON from LLM response."""
    # Try direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try extracting from markdown code block
    match = re.search(r'```(?:json)?\s*(.*?)\s*```',
                      text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    # Try everything from the first { to the last }
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            pass

    # Last resort: ask the LLM to fix its own output
    return None
