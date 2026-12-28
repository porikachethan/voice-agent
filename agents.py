# The three agents. Each one takes the state and returns what changed.
import db
import llm
from phone import listen, say, transcript

DANGER_WORDS = ["burning", "smoke", "spark", "shock", "gas leak", "जलने", "धुआ", "करंट"]


# ---------- Agent 1: Calling ----------
def calling_agent(state):
    visit = db.get_visit(state["queue"][0])
    transcript.clear()
    print(f"\n--- Visit {visit['id']}: {visit['name']}, {visit['appliance']}, {visit['slot']} ---")
    new = {"queue": state["queue"][1:], "visit": visit, "details": {}, "callback": None}

    if visit["do_not_call"]:
        return {**new, "result": "human", "reason": "On the do-not-call list, so not called"}

    for attempt in range(3):
        say(f"Hello {visit['name']}. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.")
        key = listen(visit["id"])
        db.save_response(visit["id"], f"pressed {key}" if key else "no answer")

        if key == "1":
            say("Thank you for confirming.")
            return {**new, "result": "confirm", "reason": "Customer confirmed the visit"}
        if key == "2":
            say("Your visit is cancelled. Call us any time to book again.")
            return {**new, "result": "cancelled", "reason": "Customer cancelled"}
        if key == "3":
            say("Sure, let us find another time.")
            return {**new, "result": "reschedule", "reason": "Customer changed the time"}
        if key:
            say("Sorry, that is not a valid choice.")

    return {**new, "result": "human", "reason": "Wrong key 3 times" if key else "No answer after 3 calls"}


# ---------- Agent 2: Detail ----------
def detail_agent(state):
    visit = state["visit"]
    problem = landmark = callback = None
    need_slot = state["result"] == "reschedule"
    confused = 0
    reason = state["reason"]
    ask = "Please tell me the appliance problem, a landmark near you, and your preferred time."

    def finish(result, reason):
        details = {"problem": problem, "landmark": landmark}
        return {"result": result, "reason": reason, "details": details, "callback": callback}

    for turn in range(6):
        say(ask)
        reply = listen(visit["id"])
        db.save_response(visit["id"], reply or "silent")

        # Safety first: checked without the LLM
        if any(word in reply.lower() for word in DANGER_WORDS):
            problem = reply
            say("This may be unsafe. If you can do it safely, switch it off and unplug it. Our team will contact you urgently.")
            return finish("human", "URGENT: " + reply)

        try:
            info = llm.read_reply(ask, reply or "(silent)")
        except Exception as error:
            say("A colleague will help you with this.")
            return finish("human", f"LLM failed: {error}")

        problem = info.problem or problem
        landmark = info.landmark or landmark

        if info.urgent:
            say("This may be unsafe. If you can do it safely, switch it off and unplug it. Our team will contact you urgently.")
            return finish("human", "URGENT: " + reply)
        if info.intent == "do_not_call":
            db.sql.execute("UPDATE customers SET do_not_call = true WHERE id = %s", [visit["customer_id"]])
            say("Understood. We will not call you again.")
            return finish("human", "Customer said do not call again")
        if info.intent == "cancel":
            say("Your visit is cancelled.")
            return finish("cancelled", "Customer cancelled while talking")
        if info.intent == "not_home":
            need_slot = True

        if info.question:
            try:
                answer = llm.answer_question(info.question)
            except Exception:
                answer = None
            say(answer or "I do not have that information. A colleague will get back to you.")
            if not answer:
                callback = info.question

        # Time slot
        full = False
        if info.slot == "unclear":
            need_slot = True
            confused += 1
        elif info.slot == visit["slot"]:
            need_slot = False
        elif info.slot != "none":
            if db.move_visit(visit["id"], info.slot):
                need_slot = False
                reason = f"Moved from {visit['slot']} to {info.slot}"
                visit = db.get_visit(visit["id"])
            else:
                need_slot = full = True
                confused += 1
        elif info.intent == "unclear":
            confused += 1

        if confused == 2:
            say("A colleague will help you with this.")
            return finish("human", "Unclear: " + (reply or "customer was silent"))

        # What to ask next
        if need_slot:
            free = sorted({p["slot"] for p in db.free_places()})
            if not free:
                say("Tomorrow is full. A colleague will help you.")
                return finish("human", "No free slot tomorrow")
            ask = ("Sorry, that slot is full. " if full else "") + "Which slot do you want: " + " or ".join(free) + "?"
        elif not problem:
            ask = "What is the problem with the appliance?"
        elif not landmark:
            ask = "What is a landmark near your home?"
        else:
            say(f"Your visit is set for tomorrow, {visit['slot']}. Thank you.")
            return finish("confirmed", reason)

    say("A colleague will help you with this.")
    return finish("human", "Could not get all the details")


# ---------- Agent 3: Decision ----------
def decision_agent(state):
    # 1. Fill free slots. The person waiting longest chooses first.
    waiting = db.sql.execute("SELECT * FROM waiting_list ORDER BY days_waiting DESC").fetchall()
    for person in waiting:
        free = db.free_places()
        if not free:
            break
        preferred = [p for p in free if p["slot"] == person["preferred_slot"]]
        place = (preferred or free)[0]
        reason = (f"Waiting {person['days_waiting']} days, "
                  + ("got preferred slot" if preferred else "preferred slot was full") + ", call to confirm")
        db.sql.execute("""INSERT INTO visits (customer_id, technician_id, slot, appliance, status, reason)
                          VALUES (%s, %s, %s, %s, 'needs_call', %s)""",
                       [person["customer_id"], place["technician_id"], place["slot"], person["appliance"], reason])
        db.sql.execute("DELETE FROM waiting_list WHERE id = %s", [person["id"]])

    # 2. Copy every active visit into the final schedule
    db.sql.execute("DELETE FROM schedule")
    db.sql.execute("""INSERT INTO schedule (visit_id, technician_id, visit_date, slot, status, reason)
                      SELECT id, technician_id, visit_date, slot, status, reason
                      FROM visits WHERE status <> 'cancelled'""")
    return {}
