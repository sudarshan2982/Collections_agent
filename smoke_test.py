from agent import new_session, run_turn
import time
import datetime

def play(scenario_name, messages):
    print(f"\n{'='*60}")
    print(f"🎬 {scenario_name}")
    print(f"{'='*60}")
    
    s = new_session()
    # Print the exact start date and time
    start_str = datetime.datetime.fromisoformat(s['start_time']).strftime("%Y-%m-%d %H:%M:%S")
    print(f"⏱️  START TIME: {start_str}")
    print(f"AGENT: {s['history'][0]['content']}\n")
    
    for m in messages:
        print(f"YOU:   {m}")
        r = run_turn(s, m)
        print(f"AGENT: {r['reply']}")
        
        print(f"       [State: {r['next_state']} | Promise: {r['promise_amount']} | Date: {r['promise_date']} | Retries: {r['retries']} | Fallback: {r['fallback']}]\n")
        
        if s["state"] in ["end", "escalate", "close"]:
            print(f"🛑 [Chat Ended: {s['state']}]")
            break
            
        time.sleep(0.5)

# --- RUN THE TESTS ---

# 1. Relative Days (Within 7 days)
play("1: Relative Days (3 days)", ["I'm Messi", "4321", "I can pay 300 in 3 days", "yes"])

# 2. Relative Days (Exceeds 7 days)
play("2: Relative Days - Exceeds Limit (10 days)", ["I'm Messi", "4321", "I can pay 100 in 10 days"])

# 3. Word-based Relative Time (Within limit)
play("3: Relative Time (in a week)", ["I'm Messi", "4321", "I can pay 200 in a week", "yes"])

# 4. Word-based Relative Time (Exceeds limit)
play("4: Relative Time - Exceeds Limit (one month)", ["I'm Messi", "4321", "I can pay 500 in one month"])

# 5. Standard weekday (Regression)
play("5: Standard Weekday (Friday)", ["I'm Messi", "4321", "I can pay 500 on Friday", "Yes, that's right"])