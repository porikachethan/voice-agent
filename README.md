# Voice AI Agent for Repair Visits

An AI agent system for a home appliance repair service. It calls customers about tomorrow's visit, collects details in Hindi or English, and builds the technician schedule. Unsafe or unclear cases go to a human.

The phone is a text simulation and all data is mock data: 10 visits, 3 technicians and 4 customers on a waiting list.

**Main idea:** the LLM understands language. Python and SQL make the decisions.

## Links

| Item | Link |
|---|---|
| Demo video (3 minutes) | https://drive.google.com/drive/folders/1QXRMUREUMtdM5cGHyfMP4ZrjeEELADCw?usp=sharing |
| LangSmith trace: | success |
| Results of the 8 test cases | [results.md](results.md) |
| Integration design | [integration.md](integration.md) |
| Fine-tuning samples | [finetune.jsonl](finetune.jsonl) |

## How it works

![Flow diagram](flow.png)

1. **Calling agent** plays the menu: press 1 to confirm, 2 to cancel, 3 to reschedule. It saves every response, including no answer and wrong key, and tries up to 3 times.
2. **Detail agent** asks for the appliance problem, a landmark and a time slot. The LLM turns each reply into JSON. Customer questions are answered from the FAQ.
3. **Human handoff** marks urgent, unclear and unreachable cases for a person.
4. **Decision agent** runs after the last call. It fills free slots from the waiting list and writes the final schedule, with a one-line reason for each visit.

## Tools

| Tool | Used for |
|---|---|
| LangGraph | Connects the agents with state and conditional routing |
| LangChain + Gemini | Prompts, model calls and structured output |
| ChromaDB | RAG search over the FAQ and price list |
| PostgreSQL | Customers, visits, technicians, waiting list, responses, schedule |
| MongoDB | Transcripts, extracted details and decisions |
| LangSmith | Traces of every run |

## Files

| File | Job |
|---|---|
| `main.py` | Runs all 10 calls, or one call that you answer |
| `graph.py` | LangGraph flow and routing |
| `agents.py` | The three agents |
| `llm.py` | Reads replies into JSON and answers questions (RAG) |
| `db.py` | PostgreSQL and MongoDB |
| `phone.py` | Simulated phone |
| `setup.sql` | Table schema and mock data |
| `schedule_query.sql` | Tomorrow's schedule by technician |
| `faq.txt` | FAQ and price list |
| `test_cases.py` | Runs the 8 test cases and writes `results.md` |

## Setup

You need Python 3.12 or newer, PostgreSQL, MongoDB and a Gemini API key.

**1. Install the packages**

```bash
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

**2. Prepare the databases**

- PostgreSQL: create an empty database named `repairs`. The tables are made automatically.
- MongoDB: start the server. The database is made on the first run.

**3. Create the `.env` file**

```bash
copy .env.example .env         # Mac/Linux: cp .env.example .env
```

| Setting | Value |
|---|---|
| `GOOGLE_API_KEY` | Key from https://aistudio.google.com/apikey |
| `MODEL` | `google_genai:gemini-3.8-flash` |
| `DATABASE_URL` | `postgresql://postgres:PASSWORD@localhost:5432/repairs` |
| `MONGO_URL` | `mongodb://localhost:27017` |
| `LANGSMITH_TRACING` | `true` to record traces |
| `LANGSMITH_API_KEY` | Key from https://smith.langchain.com |
| `LANGSMITH_PROJECT` | `voice-agent` |

`.env` is in `.gitignore`, so keys are never uploaded.

## Run

```bash
python db.py           # check both databases
python main.py         # all 10 calls, then the schedule
python main.py 1       # you play the customer of visit 1
python test_cases.py   # the 8 test cases
```

Each command first resets the databases to the mock data.

## Test cases

| # | Customer | What the system does |
|---|---|---|
| 1 | Presses 7 | Says the key is not valid and repeats the menu. Human after 3 tries |
| 2 | Does not answer | Calls 3 times and saves each try. Human, slot is kept |
| 3 | Presses 1, then "Actually, I will not be home" | The latest answer wins. Offers the free slots and moves the visit |
| 4 | "Come sometime after lunch, maybe" | Does not guess. Asks for an exact slot. Human if still unclear |
| 5 | Asks for a full slot | Says it is full and offers free slots. The old slot is kept until the move works |
| 6 | Reports a burning smell | Gives safety advice, stops the questions, urgent handoff |
| 7 | "How much will the repair cost?" | Says it does not know, notes it for a human, continues the call |
| 8 | "Do not call me again" | Saves the request and never dials again. A human settles the visit |

Full conversations are in [results.md](results.md).

## Databases

### Why two databases

- **PostgreSQL** holds data that is linked and must be exact. A visit belongs to a customer, a technician and a slot, and the database itself enforces the booking rules.
- **MongoDB** holds call records. Each call has a different length and shape, is written once, and is read as one document.

### No double booking

```sql
CREATE UNIQUE INDEX no_double_booking
  ON visits (technician_id, visit_date, slot) WHERE status <> 'cancelled';
```

The code looks for a free slot first, but PostgreSQL has the final say. If two bookings reach the same technician slot together, the second is rejected and the agent tries another technician. The `schedule` table has the same unique rule.

### SQL query: tomorrow's schedule by technician

```sql
SELECT t.name AS technician, s.slot, c.name AS customer, s.status, s.reason
FROM schedule s
JOIN technicians t ON t.id = s.technician_id
JOIN visits v ON v.id = s.visit_id
JOIN customers c ON c.id = v.customer_id
WHERE s.visit_date = CURRENT_DATE + 1
ORDER BY t.name, array_position(ARRAY['9-11', '11-1', '2-4', '4-6'], s.slot);
```

The full table schema is in [setup.sql](setup.sql).

### MongoDB query: cases sent to a human

```js
db.calls.find({ sent_to_human: true })
```

Example of one saved document:

```json
{
  "visit_id": 6,
  "customer": "Rohit",
  "transcript": [
    "Agent: Hello Rohit. Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule.",
    "Customer: 1",
    "Agent: Thank you for confirming.",
    "Agent: Please tell me the appliance problem, a landmark near you, and your preferred time.",
    "Customer: There is a burning smell from the geyser",
    "Agent: This may be unsafe. If you can do it safely, switch it off and unplug it. Our team will contact you urgently."
  ],
  "details": { "problem": "There is a burning smell from the geyser", "landmark": null },
  "decision": "human",
  "reason": "URGENT: There is a burning smell from the geyser",
  "callback": null,
  "sent_to_human": true
}
```

## RAG

Each entry in `faq.txt` is stored in ChromaDB as a vector. For a question, the 3 closest entries go to the LLM, which must answer only from them and say whether the answer was found. If it was not, the agent says so and passes the question to a human.

## Structured output

Every customer reply becomes this JSON:

```json
{
  "intent": "ok",
  "problem": "fridge not cooling",
  "landmark": "near Shiv temple",
  "slot": "9-11",
  "question": null,
  "urgent": false
}
```

`slot` can also be `unclear`, so the model never has to guess a vague time. The 10 training examples in [finetune.jsonl](finetune.jsonl) use the same format.

## Design choices

- **Danger words are checked before the LLM**, so safety does not depend on the model.
- **If the LLM fails, the visit goes to a human.** The system does not guess.
- **Cases sent to a human keep their slot** until a person decides.
- **The longest wait chooses first** from the free slots. These visits are marked `needs_call`, because nobody has phoned them yet.
- **"Do not call me again" does not cancel the visit.** It only stops the calls.

## LangSmith traces

- **Success:** `python main.py`, shown as `all-10-calls`.
- **Failed:** set `MODEL=google_genai:wrong-model`, then run `python main.py 1`. The model call fails and the visit goes to a human.

## Limits

- The phone is simulated. A real one would replace `phone.py` with Twilio or Exotel.
- The agent speaks English, but understands Hindi and English replies.
- Technician skills and travel time are not considered.
- The human handoff is a saved list, not a live dashboard.
