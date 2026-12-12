import streamlit as st
import time
from agent import new_session, run_turn

st.set_page_config(page_title="Collections AI Agent", page_icon="🤖")
st.title("🤖 Simulated Collections Chat Agent")
st.markdown("A compliance-first GenAI assistant for debt recovery. **Synthetic data only.**")

# Initialize session state
if "session" not in st.session_state:
    st.session_state.session = new_session()
    st.session_state.messages = [{"role": "assistant", "content": st.session_state.session["history"][0]["content"]}]
    st.session_state.chat_over = False

# Display chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Chat input
if not st.session_state.chat_over:
    if prompt := st.chat_input("Type your message here..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
            
        # Run agent
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = run_turn(st.session_state.session, prompt)
                st.write(result["reply"])
                
        # Add assistant message
        st.session_state.messages.append({"role": "assistant", "content": result["reply"]})
        
        # Check if chat over
        if st.session_state.session["state"] in ["end", "escalate", "close"]:
            st.session_state.chat_over = True
            st.rerun()

# Show Sidebar with Internal State
with st.sidebar:
    st.header("🖥️ Live Agent State")
    s = st.session_state.session
    
    if s["state"] == "escalate":
        st.error("🚨 ESCALATED TO HUMAN")
    elif s["state"] == "close":
        st.success("✅ PROMISE CONFIRMED")
    elif s["state"] == "end":
        st.warning("🛑 CHAT ENDED")
    else:
        st.info("🟢 ACTIVE")
        
    st.write(f"**Workflow State:** `{s['state']}`")
    st.write(f"**Identity Verified:** {'✅' if s['verified'] else '❌'}")
    st.write(f"**Disclosure Sent:** {'✅' if s['disclosed'] else '❌'}")
    
    st.divider()
    p = s.get("promise")
    if p:
        st.write(f"**Secured Promise:** ${p['amount']:,.2f} on {p['date']}")
    else:
        st.write("**Secured Promise:** None yet")
        
    st.divider()
    if st.button("Reset Chat"):
        st.session_state.clear()
        st.rerun()