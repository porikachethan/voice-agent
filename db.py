# All database work is in this file.
import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row
from pymongo import MongoClient

load_dotenv()  # reads the .env file

# Connect to both databases
sql = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, row_factory=dict_row)
mongo = MongoClient(os.environ["MONGO_URL"])["repairs"]


def reset():
    """Start again with fresh mock data."""
    sql.execute(open("setup.sql", encoding="utf-8").read())
    mongo.calls.delete_many({})


def get_visit(visit_id):
    return sql.execute("""
        SELECT v.*, c.name, c.do_not_call FROM visits v
        JOIN customers c ON c.id = v.customer_id WHERE v.id = %s""", [visit_id]).fetchone()


def save_response(visit_id, response):
    sql.execute("INSERT INTO call_responses (visit_id, response) VALUES (%s, %s)", [visit_id, response])


def free_places():
    """Every technician + slot that nobody has booked."""
    return sql.execute("""
        SELECT t.id AS technician_id, s.slot
        FROM technicians t
        CROSS JOIN unnest(ARRAY['9-11', '11-1', '2-4', '4-6']) AS s(slot)
        WHERE NOT EXISTS (SELECT 1 FROM visits v
            WHERE v.technician_id = t.id AND v.slot = s.slot
            AND v.visit_date = CURRENT_DATE + 1 AND v.status <> 'cancelled')
        ORDER BY t.id""").fetchall()


def move_visit(visit_id, slot):
    """Move a visit to a new slot. Returns False if the slot is full."""
    for place in free_places():
        if place["slot"] == slot:
            try:
                sql.execute("UPDATE visits SET technician_id = %s, slot = %s WHERE id = %s",
                            [place["technician_id"], slot, visit_id])
                return True
            except psycopg.errors.UniqueViolation:
                pass  # someone else took it just now, try the next technician
    return False


if __name__ == "__main__":  # python db.py -> check both databases
    reset()
    print("PostgreSQL OK:", sql.execute("SELECT count(*) FROM visits").fetchone()["count"], "visits")
    print("MongoDB OK:", mongo.calls.count_documents({}), "saved calls")
