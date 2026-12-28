# Runs the 8 test cases and writes results.md
import db
import phone
from graph import run

# (case, visit id, customer answers, expected status, expected slot, sent to human?)
CASES = [
    ("Presses 7", 1, ["7", "7", "7"], "human", "9-11", True),
    ("Does not answer", 2, ["", "", ""], "human", "9-11", True),
    ("Presses 1, then says: Actually, I will not be home", 5,
     ["1", "Actually, I will not be home", "4 to 6 is fine", "Microwave is not heating, near Lake Park"],
     "confirmed", "4-6", False),
    ("Says: Come sometime after lunch, maybe", 6,
     ["3", "Come sometime after lunch, maybe", "Not sure, I will see"], "human", "11-1", True),
    ("Asks for a slot that is full", 7,
     ["3", "Machine is not draining, opposite SBI bank, 9 to 11 please", "4 to 6 then"],
     "confirmed", "4-6", False),
    ("Reports a burning smell", 9, ["1", "There is a burning smell from the fridge"], "human", "4-6", True),
    ("Asks: How much will the repair cost?", 1,
     ["1", "How much will the repair cost?", "Fridge is not cooling, near City Mall"],
     "confirmed", "9-11", True),
    ("Says: Do not call me again", 10, ["1", "Do not call me again"], "human", "4-6", True),
]

passed = 0
with open("results.md", "w", encoding="utf-8") as file:
    file.write("# Results of the 8 test cases\n")
    for number, (title, visit_id, answers, status, slot, human) in enumerate(CASES, start=1):
        db.reset()
        phone.answers.clear()
        phone.answers[visit_id] = list(answers)
        run([visit_id], f"case-{number}")

        visit = db.get_visit(visit_id)
        call = db.mongo.calls.find_one({"visit_id": visit_id})
        ok = visit["status"] == status and visit["slot"] == slot and call["sent_to_human"] == human
        passed += ok
        print("  PASS" if ok else f"  FAIL (got {visit['status']}, {visit['slot']})")

        file.write(f"\n## Case {number}: {title} - {'PASS' if ok else 'FAIL'}\n\n")
        file.writelines(f"- {line}\n" for line in call["transcript"])
        file.write(f"\n**Result:** {visit['status']}, slot {visit['slot']}. **Reason:** {visit['reason']}. "
                   f"**Sent to human:** {'yes' if call['sent_to_human'] else 'no'}\n")

print(f"\n{passed} of 8 passed. See results.md")
