from agent import new_session, run_turn

def main():
    print("=========================================")
    print("🤖 COLLECTIONS AGENT TERMINAL TEST")
    print("=========================================")
    
    session = new_session()
    
    # Print the initial greeting
    print(f"\nAgent: {session['history'][0]['content']}")
    
    while session["state"] not in ["end", "escalate", "close"]:
        user_msg = input("\nYou: ")
        if not user_msg.strip():
            continue
            
        result = run_turn(session, user_msg)
        
        print(f"Agent: {result['reply']}")
        print(f"   [State: {session['state']} | Verified: {session['verified']} | Disclosed: {session['disclosed']}]")
        
    print("\n=========================================")
    print("CONVERSATION ENDED")
    print("=========================================")

if __name__ == "__main__":
    main()