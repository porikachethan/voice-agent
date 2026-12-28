# python main.py      -> calls all 10 customers with ready answers
# python main.py 1    -> you play the customer of visit 1
import sys

import db
import phone
from graph import run

db.reset()

if len(sys.argv) > 1:
    run([int(sys.argv[1])], "my-call")
else:
    phone.answers.update({
        1: ["1", "Fridge is not cooling, near City Mall. How can I pay?"],
        2: ["2"],
        3: ["1", "फ्रिज ठंडा नहीं कर रहा, शिव मंदिर के पास"],
        4: ["3", "AC is making noise, near the station, 2 to 4 is good"],
        5: ["", "", ""],
        6: ["1", "There is a burning smell from the geyser"],
        7: ["1", "Machine is not draining, opposite SBI bank. How much will the repair cost?"],
        8: ["7", "1", "AC ठंडा नहीं कर रहा", "गणेश चौक के पास"],
        9: ["2"],
        10: ["1", "Do not call me again"],
    })
    run(list(range(1, 11)), "all-10-calls")

print("\nTOMORROW'S SCHEDULE (PostgreSQL)")
for row in db.sql.execute(open("schedule_query.sql").read()):
    print(f"  {row['technician']:<6} {row['slot']:<5} {row['customer']:<9} {row['status']:<11} {row['reason']}")

print("\nSENT TO A HUMAN (MongoDB)")
for call in db.mongo.calls.find({"sent_to_human": True}):
    print(f"  Visit {call['visit_id']} {call['customer']}: {call['callback'] or call['reason']}")
