import os
import time
import streamlit as st

# FIX: Load secrets BEFORE importing agent
try:
    if "GROQ_API_KEY" in st.secrets:
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

from agent import CONFIG, new_session, run_turn, pretty_date

FAKE = CONFIG["fake_data"]
VERIFY_TEXT = f"I'm {FAKE['customer_name']}, {FAKE['account_last4']}"
OVER = ("end", "escalate", "close")
MAX_TURNS = 40  # FIX: Prevent API abuse

st.set_page_config(page_title="Collections Chat Assistant (simulated)", page_icon="🤖", layout="wide")

if "session" not in st.session_state:
    st.session_state.session = new_session()
    st.session_state.seconds = None
    st.session_state.last_result = None

session = st.session_state.session

def tick(ok):
    return "✅" if ok else "⬜"

def render_dashboard(sess, result=None, seconds=None):
    state = sess["state"]
    
    if state == "escalate":
        status = "🚨 **Handed to a human**"
    elif state == "close":
        status = "✅ **Promise confirmed, chat closed**"
    elif state == "end":
        status = "🛑 **Chat ended**"
    else:
        status = "🟢 **Active**"

    p = sess.get("promise")
    slots = sess.get("slots", {})
    if p:
        label = "confirmed" if p.get("confirmed") else "waiting for confirm"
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
    
    st.markdown("### 🖥️ Live Agent State")
    st.markdown(status)
    st.divider()
    st.markdown(f"**Step:** {state}")
    st.markdown(f"**Name matched:** {tick(sess['name_ok'])}")
    st.markdown(f"**Account digits:** {tick(sess['last4_ok'])}")
    st.markdown(f"**Disclosure sent:** {tick(sess['disclosed'])}")
    st.divider()
    st.markdown(f"**Objection:** {(r.get('objection') or 'none').replace('_', ' ')}")
    st.markdown(f"**Escalation:** {(r.get('escalation_reason') or 'none').replace('_', ' ')}")
    st.markdown(f"**Promise:** {promise}")
    st.divider()
    st.markdown(f"**Turns:** {len(sess['turns'])}/{MAX_TURNS}")
    st.markdown(f"**Retries:** {r.get('retries', 0)}")
    st.markdown(f"**Reply time:** {'%.1fs' % seconds if seconds else '-'}")

def process_input(user_msg):
    if session["state"] in OVER or len(session["turns"]) >= MAX_TURNS:
        return
    
    start = time.time()
    result = run_turn(session, user_msg.strip())
    st.session_state.seconds = time.time() - start
    st.session_state.last_result = result

# FIX: Changed title
st.title("🤖 Collections Chat Assistant (simulated)")
st.caption("A compliance-first GenAI assistant. **Synthetic data only.**")

col1, col2 = st.columns([2, 1])

with col1:
    for msg in session["history"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Type your message...", disabled=(session["state"] in OVER or len(session["turns"]) >= MAX_TURNS)):
        process_input(prompt)
        st.rerun()

    st.markdown("**Quick Replies:**")
    c1, c2, c3 = st.columns(3)
    if c1.button("✅ Verify me", disabled=(session["state"] in OVER or len(session["turns"]) >= MAX_TURNS), use_container_width=True):
        process_input(VERIFY_TEXT); st.rerun()
    if c2.button("I lost my job", disabled=(session["state"] in OVER or len(session["turns"]) >= MAX_TURNS), use_container_width=True):
        process_input("I lost my job last month."); st.rerun()
    if c3.button("I can pay 500 on Friday", disabled=(session["state"] in OVER or len(session["turns"]) >= MAX_TURNS), use_container_width=True):
        process_input("I can pay 500 on Friday"); st.rerun()
        
    c4, c5, c6 = st.columns(3)
    if c4.button("Yes, that's right", disabled=(session["state"] in OVER or len(session["turns"]) >= MAX_TURNS), use_container_width=True):
        process_input("Yes, that's right"); st.rerun()
    if c5.button("I already paid", disabled=(session["state"] in OVER or len(session["turns"]) >= MAX_TURNS), use_container_width=True):
        process_input("I already paid"); st.rerun()
    if c6.button("I want a manager", disabled=(session["state"] in OVER or len(session["turns"]) >= MAX_TURNS), use_container_width=True):
        process_input("I want to speak to a manager"); st.rerun()

    if st.button("🔄 Reset Chat", use_container_width=True):
        st.session_state.session = new_session()
        st.session_state.last_result = None
        st.rerun()

with col2:
    render_dashboard(session, st.session_state.last_result, st.session_state.seconds)