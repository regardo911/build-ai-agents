# Book fixes

Two places where the code here differs from the printed code, and why. (Files also open with a one-line comment, and packages have version numbers.)

## Chapter 7: a failed email loses the finished report

Type `y` with a wrong Gmail app password and the printed `email_tool.py` stops the whole run. The research is done and paid for, but no file is saved:

```
Send this email? (y/n) Run failed: SMTPAuthenticationError: (535, b'5.7.8 Username and Password not accepted...')
The research service is unavailable right now. Please try again in a few minutes.
```

The `email_tool.py` here catches the error, says what went wrong and lets the agent finish. The report is saved:

```
Send this email? (y/n) Email failed: SMTPAuthenticationError: (535, b'5.7.8 Username and Password not accepted...')
Tokens used: 18443
```

It does the same when the `EMAIL_FROM` line is missing from `.env`. Chapter 10's copy has the fix too.

## Chapter 5: Git can upload your reports

The printed `.gitignore` covers your keys. It doesn't cover the reports, which land in the same folder:

```
$ git status --short
?? .gitignore
?? ai_agents_report.md
```

Every `.gitignore` here also has the line `*_report.md`. Built your own from the book? Add that line before you publish the folder.
