-- Deletes the old tables and makes them again with mock data
DROP TABLE IF EXISTS schedule, call_responses, waiting_list, visits, technicians, customers;

CREATE TABLE customers (
  id SERIAL PRIMARY KEY,
  name TEXT,
  phone TEXT,
  do_not_call BOOLEAN DEFAULT false
);

CREATE TABLE technicians (
  id SERIAL PRIMARY KEY,
  name TEXT
);

CREATE TABLE visits (
  id SERIAL PRIMARY KEY,
  customer_id INT REFERENCES customers,
  technician_id INT REFERENCES technicians,
  visit_date DATE DEFAULT CURRENT_DATE + 1,
  slot TEXT CHECK (slot IN ('9-11', '11-1', '2-4', '4-6')),
  appliance TEXT,
  problem TEXT,
  landmark TEXT,
  status TEXT DEFAULT 'booked',   -- booked, confirmed, cancelled, human, needs_call
  reason TEXT DEFAULT 'Not called yet'
);

-- The same technician slot cannot be booked twice (cancelled visits do not count)
CREATE UNIQUE INDEX no_double_booking
  ON visits (technician_id, visit_date, slot) WHERE status <> 'cancelled';

CREATE TABLE waiting_list (
  id SERIAL PRIMARY KEY,
  customer_id INT REFERENCES customers,
  appliance TEXT,
  preferred_slot TEXT,
  days_waiting INT
);

CREATE TABLE call_responses (
  id SERIAL PRIMARY KEY,
  visit_id INT REFERENCES visits,
  response TEXT,
  saved_at TIMESTAMP DEFAULT now()
);

CREATE TABLE schedule (
  id SERIAL PRIMARY KEY,
  visit_id INT REFERENCES visits,
  technician_id INT REFERENCES technicians,
  visit_date DATE,
  slot TEXT,
  status TEXT,
  reason TEXT,
  UNIQUE (technician_id, visit_date, slot)
);

INSERT INTO technicians (name) VALUES ('Ravi'), ('Salim'), ('Anita');

INSERT INTO customers (name, phone) VALUES
  ('Meena', '+910000000001'), ('Arjun', '+910000000002'), ('Sunita', '+910000000003'),
  ('Imran', '+910000000004'), ('Kavya', '+910000000005'), ('Rohit', '+910000000006'),
  ('Lakshmi', '+910000000007'), ('Deepak', '+910000000008'), ('Fatima', '+910000000009'),
  ('Joseph', '+910000000010'), ('Pooja', '+910000000011'), ('Nikhil', '+910000000012'),
  ('Harpreet', '+910000000013'), ('Vikram', '+910000000014');

-- 10 visits. 9-11 and 11-1 are full. Anita is free at 2-4 and 4-6.
INSERT INTO visits (customer_id, technician_id, slot, appliance) VALUES
  (1, 1, '9-11', 'fridge'),          (2, 2, '9-11', 'washing machine'), (3, 3, '9-11', 'fridge'),
  (4, 1, '11-1', 'AC'),              (5, 2, '11-1', 'microwave'),       (6, 3, '11-1', 'geyser'),
  (7, 1, '2-4', 'washing machine'),  (8, 2, '2-4', 'AC'),
  (9, 1, '4-6', 'fridge'),           (10, 2, '4-6', 'microwave');

INSERT INTO waiting_list (customer_id, appliance, preferred_slot, days_waiting) VALUES
  (11, 'fridge', '9-11', 5), (12, 'AC', '2-4', 4), (13, 'geyser', '4-6', 3), (14, 'microwave', '9-11', 2);
