# A pretend phone. The agent prints, and the customer's answers come from a list or your keyboard.
answers = {}     # {visit_id: ["1", "Fridge is not cooling"]}   "" means no answer
transcript = []  # everything said in the current call


def say(message):
    print("  Agent   :", message)
    transcript.append("Agent: " + message)


def listen(visit_id):
    if visit_id in answers:
        reply = answers[visit_id].pop(0) if answers[visit_id] else ""
        print("  Customer:", reply or "(no answer)")
    else:
        reply = input("  You     : ").strip()
    transcript.append("Customer: " + (reply or "(no answer)"))
    return reply
