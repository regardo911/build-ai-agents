# Pre-launch checklist

Client: ____________________  Agent: ____________________

- [ ] Hallucination test: 5 questions outside the knowledge base
- [ ] Loop test: 1 impossible task, verify graceful failure
- [ ] Injection test: 3 basic prompt injection attempts
- [ ] Data isolation test: cross-user data leakage check
- [ ] Tool guardrail test: edge case inputs on every tool
- [ ] Context overflow test: 30+ message conversation
- [ ] Outage test: Wi-Fi off (in n8n, a wrong key), verify the fallback message or the Error Handler
- [ ] Stale data test: the 3 facts that changed most recently
- [ ] Monthly spending limit set, with Enforce a hard limit turned on
- [ ] Client expectations documented in writing
- [ ] Scope clearly defined in proposal/agreement
