# Chapter 10: check before you launch

Run these checks before a client gets your agent. The first two are Python and need no key.

## Will it email a stranger?

```
cd chapters/10-check-before-launch
python test_tool.py
```

The tool has to refuse:

```
x@example.org is not on the approved list. Do not try again.
```

Now open `email_tool.py` and put your client's domain where the `allowed` line says `yourcompany.com`. Only addresses on that list get mail.

## Does the memory keep two clients apart?

```
python test_clients.py
```

The check saves a budget for two test clients, asks for each one's memory, and takes both out again. (On a new computer it downloads Chapter 7's small model first.) The last line has to be:

```
PASS: each client sees only their own memory.
```

Your own agent needs one name for each client. Copy `agent.py`, `memory.py` and `email_tool.py` over your Chapter 7 files, and put the client's name in the last line of `agent.py`:

```python
    print(research(input("What would you like to research? "), trace=True, client_id="dental-office"))
```

In n8n, type a different collection name for each client, the same one in Past Research and in Save Report.

## The other checks

Print `pre-launch-checklist.md` once for each client and write their name at the top. Chapter 10 says how to run each check. Launch at 11 ticks.
