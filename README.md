# 🤖 Simulated Collections Chat Agent

An intelligent, compliance-first GenAI assistant for debt recovery. Built with Python, Gradio, and the Groq API (OpenAI GPT-OSS-20B). 

## 🏗️ Architecture: The Hybrid Approach
Building a collections agent requires both empathy and strict compliance. To achieve this, I used a **Hybrid State Machine**:
1. **Python controls the rules:** Identity verification, dispute handling, date math, and stop requests are 100% deterministic Python code. The AI can never hallucinate a date or leak debt info.
2. **The LLM controls the conversation:** The AI (OpenAI GPT-OSS-20B via Groq) is only called to handle empathy, hardship negotiations, and general questions. 

👉 **[Click here to try the Live Demo on Streamlit](https://collections-ai-agent.streamlit.app/)**

```mermaid
graph TD
    A[Start] --> B(Verify Identity)
    B -->|Name & Last 4 Digits| C{Verified?}
    C -->|No| B
    C -->|Yes| D[Disclose Debt]
    D --> E(Negotiation)
    E -->|Offer Amount & Date| F[Python Validates Date/Amount]
    F -->|Valid| G[Confirm Promise]
    G -->|Customer Says Yes| H[Close & Log]
    E -->|Hardship/Question| I[LLM Generates Empathy]
    E -->|Dispute/Already Paid| J[Escalate to Human]
    
