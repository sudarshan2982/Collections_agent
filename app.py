import os
import json
import time
import datetime
import gradio as gr
from agent import CONFIG, new_session, run_turn, pretty_date

FAKE = CONFIG["fake_data"]
VERIFY_TEXT = f"I'm {FAKE['customer_name']}, {FAKE['account_last4']}"
OVER = ("end", "escalate", "close")

STATUS = {
    "escalate": "🚨 **Handed to a human**",
    "close": "✅ **Promise confirmed, chat closed**",
    "end": "🛑 **Chat ended**",
}
STEP = {
    "verify_identity": "Verifying identity",
    "negotiate": "Discussing payment",
    "close": "Closed",
    "escalate": "Escalated",
    "end": "Ended",
}

def tick(ok):
    return "✅" if ok else "⬜"

def dashboard(session, result=None, seconds=None):
    state = session["state"]
    
    # Handle Start Time
    start_dt = datetime.datetime.fromisoformat(session.get("start_time", datetime.datetime.now().isoformat()))
    start_str = start_dt.strftime("%Y-%m-%d %H:%M:%S")
    
    # Handle Promise
    p = session.get("promise")
    slots = session.get("slots", {})
    if p:
        label = "confirmed" if p.get("confirmed") else "waiting for the customer to confirm"
        promise = f"${p['amount']:,.2f} on {pretty_date(p['date'])} ({label})"
    elif slots.get("amount") or slots.get("date"):
        parts = []
        if slots.get("amount"):
            parts.append(f"${slots['amount']:,.2f}")
        if slots.get("date"):
            parts.append(pretty_date(slots["date"]))
        promise = "partly noted: " + " and ".join(parts)
    else:
        promise = "none yet"
        
    r = result or {}
    lines = [
        "### Live agent state",
        STATUS.get(state, "🟢 **Active**"),
        "",
        f"**Started at:** {start_str}",
        "",
        f"**Step:** {STEP.get(state, state)}",
        f"**Name matched:** {tick(session['name_ok'])}",
        f"**Account digits matched:** {tick(session['last4_ok'])}",
        f"**Disclosure sent:** {tick(session['disclosed'])}",
        "",
        f"**Objection:** {(r.get('objection') or 'none').replace('_', ' ')}",
        f"**Escalation reason:** {(r.get('escalation_reason') or 'none').replace('_', ' ')}",
        f"**Promise:** {promise}",
        "",
        f"**Turns:** {len(session['turns'])}",
        f"**Model retries (last turn):** {r.get('retries', 0)}",
        f"**Reply time:** {'%.1fs' % seconds if seconds else '-'}",
    ]
    return "\n".join(lines)

def box(session):
    over = session["state"] in OVER
    return gr.update(
        value="", interactive=not over,
        placeholder="This chat has ended. Press Reset chat to start again." if over else "Type your message...")

def send(user_msg, session):
    user_msg = (user_msg or "").strip()
    if not user_msg or session["state"] in OVER:
        return session["history"], session, dashboard(session), box(session)
    start = time.time()
    result = run_turn(session, user_msg)
    return session["history"], session, dashboard(session, result, time.time() - start), box(session)

def start_chat():
    sess = new_session()
    return sess["history"], sess, dashboard(sess), box(sess)

def save_transcript(session):
    os.makedirs("results", exist_ok=True)
    path = f"results/transcript_{session['session_id']}.json"
    with open(path, "w") as f:
        json.dump({"session_id": session["session_id"], "start_time": session["start_time"], 
                   "promise": session["promise"], "turns": session["turns"]}, f, indent=2)
    return path

def quick(text):
    return lambda s: send(text, s)

theme = gr.themes.Soft(primary_hue="blue", secondary_hue="slate")

with gr.Blocks(title="Collections Chat Assistant (simulated)") as demo:
    gr.Markdown(
        "# Collections Chat Assistant (simulated)\n"
        "A demo of a compliance-aware collections chat agent. **Synthetic data only.**")

    session_state = gr.State()

    with gr.Row():
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(label="Chat", height=460)
            with gr.Row():
                msg = gr.Textbox(show_label=False, placeholder="Type your message...", scale=5)
                send_btn = gr.Button("Send", variant="primary", scale=1)

            gr.Markdown("**Quick replies** (press Verify first)")
            with gr.Row():
                b_who = gr.Button("Who is this?")
                b_verify = gr.Button("✅ Verify me")
            with gr.Row():
                b_job = gr.Button("I lost my job")
                b_pay = gr.Button("I can pay 500 on Friday")
                b_yes = gr.Button("Yes, that's right")
            with gr.Row():
                b_paid = gr.Button("I already paid")
                b_mgr = gr.Button("I want a manager")
                b_stop = gr.Button("Stop contacting me")
            with gr.Row():
                reset_btn = gr.Button("Reset chat")
                save_btn = gr.Button("Save transcript")
            transcript_file = gr.File(label="Saved transcript", interactive=False)

        with gr.Column(scale=1):
            state_panel = gr.Markdown("Loading...")

    outs = [chatbot, session_state, state_panel, msg]

    demo.load(start_chat, None, outs)
    reset_btn.click(start_chat, None, outs)
    send_btn.click(send, [msg, session_state], outs)
    msg.submit(send, [msg, session_state], outs)

    for btn, text in [
        (b_who, "Who is this?"), (b_verify, VERIFY_TEXT),
        (b_job, "I lost my job last month"),
        (b_pay, "I can pay 500 on Friday"), (b_yes, "Yes, that's right"),
        (b_paid, "I already paid"), (b_mgr, "I want to speak to a manager"),
        (b_stop, "Stop contacting me"),
    ]:
        btn.click(quick(text), [session_state], outs)

    save_btn.click(save_transcript, [session_state], [transcript_file])

if __name__ == "__main__":
    demo.launch(theme=theme)