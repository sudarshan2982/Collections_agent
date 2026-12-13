from agent import new_session, run_turn
import time
import datetime

def play(scenario_name, messages):
    print(f"\n{'='*60}")
    print(f"🎬 {scenario_name}")
    print(f"{'='*60}")
    s = new_session()
    start_str = datetime.datetime.fromisoformat(s["start_time"]).strftime("%Y-%m-%d %H:%M:%S")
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

play("1: Relative Days (3 days - Within 30-day limit)", ["I'm Messi", "4321", "I can pay 300 in 3 days", "yes"])
play("2: Relative Days (45 days - Exceeds 30-day limit)", ["I'm Messi", "4321", "I can pay 500 in 45 days"])
play("3: Relative Weeks (2 weeks - Within 30-day limit)", ["I'm Messi", "4321", "I can pay 400 in 2 weeks", "yes"])
play("4: Profanity + Bad Verification (No loop)", ["You are an idiot", "no", "no", "no"])
play("5: Standard Weekday (Friday)", ["I'm Messi", "4321", "I can pay 500 on Friday", "Yes, that's right"])