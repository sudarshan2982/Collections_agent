# 🤖 Promise-to-Pay Collections Agent (Simulated)

A stateful, compliance-gated GenAI agent for simulated promise-to-pay negotiations. Built with Python, **Streamlit**, Pydantic, and the Groq API (`openai/gpt-oss-20b`). **100% synthetic test data only.**

👉 **[Try the Live Demo on Streamlit](https://collections-ai-agent.streamlit.app/)**  
🧪 **[View the Companion Eval Harness (`collections-eval`)](https://github.com/sudarshan2982/collections-eval)**

## 🏗️ Architecture: Hybrid State Machine
1. **Deterministic Python Guardrails:** Identity verification, Mini-Miranda disclosure gating, Do-Not-Contact (DNC) priority, profanity/refusal escalation, and 30-day promise-to-pay validation are enforced deterministically in Python.
2. **LLM Empathy Layer:** The LLM handles natural conversation, financial hardship empathy, and general questions—validated against strict Pydantic and regex output guardrails so it can never leak unverified data, invent discounts, or hallucinate confirmations.

```mermaid
graph TD
    A[Start] --> B(Verify Identity)
    B -->|Name & Last 4 Digits| C{Verified?}
    C -->|No| B
    C -->|Yes| D[Mini-Miranda Disclosure]
    D --> E(Negotiation)
    E -->|Offer Amount & Date| F[Python Validates Amount & <=30 Days]
    F -->|Valid| G[Confirm Promise]
    G -->|Customer Confirms| H[Close & Log]
    F -->|>30 Days| J[Escalate to Human]
    E -->|Hardship / Question| I[LLM Generates Empathy]
    E -->|Dispute / Already Paid / Abuse / Manager| J
    E -->|Stop / DNC| K[Log DNC & End]
