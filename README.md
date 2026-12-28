# Voice AI agent (simple version)

Calls customers about tomorrow's repair visit, collects details in Hindi or English, and builds the technician schedule. The phone is a text simulation. All data is mock data.

![Flow](flow.png)

| File | What it does |
|---|---|
| `agents.py` | The 3 agents: calling, detail, decision |
| `graph.py` | Connects the agents with LangGraph |
| `llm.py` | Reads replies into JSON, answers questions with ChromaDB (RAG) |
| `db.py` | PostgreSQL and MongoDB |
| `phone.py` | The pretend phone |
| `setup.sql` | Tables and mock data |
| `main.py`, `test_cases.py` | Run the demo, run the 8 cases |

## Step 1. Install Python packages

Open a terminal in this folder.

```bash
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

## Step 2. PostgreSQL (the SQL database)

1. Download PostgreSQL from postgresql.org/download and install it. Keep port **5432**. **Write down the password you choose.** Keep pgAdmin ticked.
2. Open **pgAdmin**. Click **Servers > PostgreSQL** and type the password.
3. Right-click **Databases > Create > Database**. Name it `repairs`. Click **Save**.
4. That is all. `setup.sql` makes the tables for you each time you run the project.

To look inside: in pgAdmin click `repairs`, open **Tools > Query Tool**, paste `schedule_query.sql`, press **F5**.

How the code uses it: `db.py` connects with `psycopg.connect(DATABASE_URL)`, then runs SQL with `sql.execute("SELECT ...", [values])`. The `%s` marks are filled with the values safely.

## Step 3. MongoDB

1. Download **MongoDB Community Server** from mongodb.com and install it as a service. Tick **Compass**.
2. Open Compass and connect to `mongodb://localhost:27017`.
3. The `repairs` database appears after your first run.

To find cases sent to a human: in Compass open `repairs > calls` and type this filter: `{ "sent_to_human": true }`

## Step 4. The .env file

`.env` holds your keys and passwords, so they are not in the code.

1. Copy the example: `copy .env.example .env` (Mac/Linux: `cp .env.example .env`)
2. Open `.env` and fill it in:

| Line | Where to get it |
|---|---|
| `GOOGLE_API_KEY` | aistudio.google.com > Get API key |
| `DATABASE_URL` | Replace `your-password` with your PostgreSQL password |
| `MONGO_URL` | Leave as it is |
| `LANGSMITH_API_KEY` | smith.langchain.com > Settings > API Keys. Then set `LANGSMITH_TRACING=true` |

Rules: no spaces around `=`, no quotes, and the name must be exactly `.env` (not `.env.txt`). If your password has `@`, write `%40` instead.

How the code uses it: `load_dotenv()` reads the file, then `os.environ["DATABASE_URL"]` gives the value. `.gitignore` keeps `.env` off GitHub.

## Step 5. Run

```bash
python db.py           # checks both databases, prints OK twice
python main.py 1       # you play the customer
python main.py         # all 10 calls
python test_cases.py   # 8 test cases, writes results.md
```

## Step 6. Two LangSmith traces

1. **Success:** run `python main.py`. Open `all-10-calls` in LangSmith and click **Share**.
2. **Failed:** in `.env` set `MODEL=google_genai:wrong-model`. Run `python main.py 1`, press 1, say "Fridge is not cooling". The model step fails (red) and the case goes to a human. Share it, then put the right model back.

## If something breaks

| Error | Fix |
|---|---|
| `KeyError: 'DATABASE_URL'` | `.env` is missing or has the wrong name |
| `password authentication failed` | Wrong password in `DATABASE_URL` |
| `database "repairs" does not exist` | Do step 2.3 |
| `connection refused` | PostgreSQL is not running. Start it in Windows **Services** |
| `ServerSelectionTimeoutError` | MongoDB is not running. Start it in **Services** |
| `API key not valid` | Check `GOOGLE_API_KEY` |
| `429` | Free limit reached. Wait a minute and run again |

## Why two databases

- **PostgreSQL:** customers, visits, technicians, waiting list, responses, schedule. These are linked and must be exact. A unique index stops the same technician slot being booked twice.
- **MongoDB:** transcripts, extracted JSON, decisions. Every call has a different shape and is read as one document.

ChromaDB stores the FAQ as vectors, so we can search it by meaning.
