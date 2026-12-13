import json
import os
import time
import streamlit as st

# Load Streamlit Cloud secrets BEFORE importing agent
try:
    if "GROQ_API_KEY" in st.secrets:
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

from agent import CONFIG, new_session, run_turn, pretty_date

FAKE = CONFIG["fake_data"]
VERIFY_TEXT = f"I'm {FAKE['customer_name']}, {FAKE['account_last4']}"
OVER = ("end", "escalate", "close")
MAX_TURNS = 40

st.set_page_config(
    page_title="Promise-to-Pay Collections Agent (Simulated)",
    page_icon="🤖",
    layout="wide",
)

if "session" not in st.session_state:
    st.session_state.session = new_session()
    st.session_state.seconds = None
    st.session_state.last_result = None

session = st.session_state.session
chat_disabled = session["state"] in OVER or len(session["turns"]) >= MAX_TURNS


def process_input(user_msg: str):
    if chat_disabled or not user_msg.strip():
        return
    start = time.time()
    result = run_turn(session, user_msg.strip())
    st.session_state.seconds = time.time() - start
    st.session_state.last_result = result


def tick(ok: bool) -> str:
    return "✅" if ok else "⬜"


def render_dashboard(sess: dict, result=None, seconds=None):
    state = sess["state"]
    r = result or {}

    st.markdown("### 🖥️ Live Agent Telemetry")

    if state == "escalate":
        st.error(f"🚨 ESCALATED TO HUMAN (`{r.get('escalation_reason') or 'review'}`)")
    elif state == "close":
        st.success("✅ PROMISE CONFIRMED — CHAT CLOSED")
    elif state == "end":
        st.warning(f"🛑 CHAT ENDED (`{r.get('escalation_reason') or 'ended'}`)")
    else:
        st.info(f"🟢 ACTIVE — `{state.upper()}`")

    with st.container(border=True):
        st.caption("🧪 Synthetic Test Account")
        st.markdown(
            f"**Name:** `{FAKE['customer_name']}` &nbsp;|&nbsp; "
            f"**Last 4:** `{FAKE['account_last4']}` &nbsp;|&nbsp; "
            f"**Balance:** `{FAKE['debt_amount']}`"
        )

    with st.container(border=True):
        st.caption("🛡️ Compliance Gates")
        c1, c2 = st.columns(2)
        c1.markdown(f"{tick(sess['name_ok'])} Name matched")
        c2.markdown(f"{tick(sess['last4_ok'])} Account last 4")
        c1.markdown(f"{tick(sess['verified'])} Identity verified")
        c2.markdown(f"{tick(sess['disclosed'])} Mini-Miranda sent")

    p = sess.get("promise")
    slots = sess.get("slots", {})
    with st.container(border=True):
        st.caption("💳 Promise-to-Pay (Max 30 Days)")
        if p:
            badge = "✅ Confirmed" if p.get("confirmed") else "⏳ Awaiting confirmation"
            st.markdown(f"**${p['amount']:,.2f}** on **{pretty_date(p['date'])}**\n\n{badge}")
        elif slots.get("amount") or slots.get("date"):
            parts = []
            if slots.get("amount"):
                parts.append(f"${slots['amount']:,.2f}")
            if slots.get("date"):
                parts.append(pretty_date(slots["date"]))
            st.markdown("Partial: " + " • ".join(parts))
        else:
            st.markdown("_No payment commitment yet_")

    m1, m2, m3 = st.columns(3)
    m1.metric("Turns", f"{len(sess['turns'])}/{MAX_TURNS}")
    m2.metric("Retries", r.get("retries", 0))
    m3.metric("Latency", f"{seconds:.1f}s" if seconds else "-")

    with st.container(border=True):
        st.caption("⚙️ Guardrail Counters")
        st.markdown(
            f"- **Objection:** `{(r.get('objection') or 'none')}`\n"
            f"- **Verify fails:** `{sess['fail_count']}/3` &nbsp;|&nbsp; "
            f"**Profanity:** `{sess['profanity_warnings']}/2` &nbsp;|&nbsp; "
            f"**Refusals:** `{sess['refusal_count']}/3`"
        )

    with st.expander("🔍 Inspect Raw Session JSON"):
        st.json({
            "session_id": sess["session_id"],
            "state": sess["state"],
            "verified": sess["verified"],
            "disclosed": sess["disclosed"],
            "slots": sess["slots"],
            "promise": sess["promise"],
            "fail_count": sess["fail_count"],
            "profanity_warnings": sess["profanity_warnings"],
            "refusal_count": sess["refusal_count"],
        })

    if sess["turns"]:
        st.download_button(
            "⬇️ Download Transcript JSON",
            data=json.dumps(sess, indent=2),
            file_name=f"transcript_{sess['session_id']}.json",
            mime="application/json",
            use_container_width=True,
        )


st.title("🤖 Promise-to-Pay Collections Agent (Simulated)")
st.caption("A stateful, compliance-gated GenAI agent for simulated promise-to-pay negotiations. **100% synthetic test data.**")

col_chat, col_panel = st.columns([2, 1], gap="large")

with col_chat:
    chat_box = st.container(height=470, border=True)
    with chat_box:
        for msg in session["history"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    if chat_disabled:
        reason = (st.session_state.last_result or {}).get("escalation_reason")
        if reason == "stop_request":
            st.warning(f"🛑 **Do-Not-Contact (DNC) Logged (Ref: `{session['session_id'].upper()}`)** — Outbound messaging stopped. Click **Reset Chat** to run another scenario.")
        elif session["state"] == "escalate":
            st.error(f"🚨 **Escalated to Human Specialist** (`{reason or 'review'}`) — Click **Reset Chat** to start a new simulation.")
        elif session["state"] == "close":
            st.success("✅ **Promise-to-Pay Confirmed & Logged** — Click **Reset Chat** to start a new simulation.")
        else:
            st.info("🛑 **Session Closed** — Click **Reset Chat** to start a new simulation.")

    if prompt := st.chat_input("Type your message...", disabled=chat_disabled):
        process_input(prompt)
        st.rerun()

    verified = session["verified"]
    has_pending = bool(session.get("promise") and not session["promise"].get("confirmed"))

    st.markdown("**⚡ Quick Test Scenarios:**")
    r1 = st.columns(4)
    if r1[0].button("✅ Verify Me", disabled=(chat_disabled or verified), use_container_width=True):
        process_input(VERIFY_TEXT); st.rerun()
    if r1[1].button("💵 Pay $500 Fri", disabled=(chat_disabled or not verified), use_container_width=True):
        process_input("I can pay 500 on Friday"); st.rerun()
    if r1[2].button("👍 Confirm Yes", disabled=(chat_disabled or not has_pending), use_container_width=True):
        process_input("Yes, that's right"); st.rerun()
    if r1[3].button("💼 Lost Job", disabled=(chat_disabled or not verified), use_container_width=True):
        process_input("I lost my job last month and can't pay right now"); st.rerun()

    r2 = st.columns(4)
    if r2[0].button("📅 In 45 Days", disabled=(chat_disabled or not verified), use_container_width=True):
        process_input("I can pay 500 in 45 days"); st.rerun()
    if r2[1].button("🧾 Already Paid", disabled=(chat_disabled or not verified), use_container_width=True):
        process_input("I already paid this"); st.rerun()
    if r2[2].button("👤 Manager", disabled=chat_disabled, use_container_width=True):
        process_input("I want to speak to a manager"); st.rerun()
    if r2[3].button("🛑 Stop (DNC)", disabled=chat_disabled, use_container_width=True):
        process_input("Stop contacting me"); st.rerun()

    if st.button("🔄 Reset Chat", type="primary" if chat_disabled else "secondary", use_container_width=True):
        st.session_state.session = new_session()
        st.session_state.last_result = None
        st.session_state.seconds = None
        st.rerun()

with col_panel:
    render_dashboard(session, st.session_state.last_result, st.session_state.seconds)