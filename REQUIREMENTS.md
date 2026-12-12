# Collections Agent Requirements (Simulated)

## Objective
Build an AI agent to handle initial collections conversations.

## Questions for the Client
1. What hours are we allowed to contact customers?
2. What should the agent do if the customer requests a payment plan longer than 6 months?
3. Who receives escalated chats, and what is the expected response time?
4. Which specific state/country regulations apply to this portfolio?
5. Should the agent ask for the full name, or is the first name enough for verification?

## Vague Requirements & My Assumptions
1. **Vague:** "Verify the customer."
   **Assumption:** Require full name and last 4 digits. Python code checks this; the AI is not trusted to verify. The debt cannot be mentioned until both are provided.
2. **Vague:** "Handle disputes."
   **Assumption:** Any mention of a dispute or already paid is caught by Python regex, immediately halts negotiation, and escalates to a human with a fixed reply.
3. **Vague:** "Follow the rules."
   **Assumption:** The agent will never threaten arrest, jail, or wage garnishment. The mini-Miranda is sent **exactly once, by code**, immediately after verification.
4. **Vague:** "Let them stop contact."
   **Assumption:** Python regex intercepts "STOP", logs it to `results/events.log`, and sends a fixed confirmation.

## Edge Cases Handled in Code
- **Wrong Person:** If the user says "wrong number" or "not Messi", the regex catches it. The agent ends the call politely, logs `WRONG_PARTY`, and discloses nothing.
- **Hardship:** The agent offers a payment plan instead of demanding full payment.
- **Disputes/Already Paid:** Python code forces escalation and bypasses the model entirely.

## Out of Scope (For Now)
- Real-time voice/telephony integrations.
- Actual payment processing.
- Languages other than English.