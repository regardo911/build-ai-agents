# Chapter 10: an address outside your approved domains must be refused.
from email_tool import send_email

bad = {"to": "x@example.org", "subject": "t", "body": "t"}
print(send_email.invoke(bad))
