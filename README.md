# 🤖 Simulated Collections Chat Agent

An intelligent, compliance-first GenAI assistant for debt recovery. Built with Python, Gradio, and the Groq API (OpenAI GPT-OSS-20B). 

## 🏗️ Architecture: The Hybrid Approach
Building a collections agent requires both empathy and strict compliance. To achieve this, I used a **Hybrid State Machine**:
1. **Python controls the rules:** Identity verification, dispute handling, date math, and stop-requests are 100% deterministic Python code. The AI can never hallucinate a date or leak debt info.
2. **The LLM controls the conversation:** The AI (OpenAI GPT-OSS-20B via Groq) is only called to handle empathy, hardship negotiations, and general questions. 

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


## 🛠️ How to Run Locally
1. Clone the repo and create a virtual environment:
   `python -m venv venv`
   `.\venv\Scripts\activate`
2. Install dependencies:
   `pip install -r requirements.txt`
3. Set your free Groq API key:
   `$env:GROQ_API_KEY="gsk_your_key_here"`
4. Run the UI:
   `python app.py`

## 🧪 Development Log: Found → Fixed
During development, automated testing revealed several LLM quirks. Here is how I engineered around them:

| Found (Bug) | Fixed (Engineering Solution) |
| :--- | :--- |
| **The model hallucinated dates** | Removed date math from the LLM. Python `datetime` parses the user's input (e.g., "in 3 days") and calculates the exact date. |
| **The model leaked debt info** | Python blocks the LLM from seeing debt data until identity is verified. A regex leak-check runs on every reply. |
| **The model offered illegal terms** | Added strict compliance rules to `validate()`. If the AI offers a discount, Python rejects the reply and forces a retry. |
| **JSON Mode caused API 400 crashes** | Added a fallback that turns off JSON mode if Groq rejects it, and uses regex to extract the JSON natively. |

## ⚠️ Limitations (Honest Assessment)
- **Synthetic Data Only:** This demo uses a simulated borrower and fake debt amounts.
- **Regex Boundaries:** While Python rules are strict, regex can sometimes miss highly unusual phrasing or heavy typos.
- **LLM Retries:** Small cloud models occasionally need a retry to format JSON correctly.
