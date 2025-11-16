import sqlite3, random, string, datetime, os, math
import pandas as pd
random.seed(42)

DB_PATH = 'office_database.sqlite'
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
cur.execute("PRAGMA foreign_keys = ON;")

# ------------------- CREATE TABLES -------------------
cur.execute("""
CREATE TABLE departments(
    dept_id INTEGER PRIMARY KEY,
    dept_name TEXT NOT NULL UNIQUE,      -- nominal
    dept_head TEXT
);
""")

cur.execute("""
CREATE TABLE offices(
    office_id INTEGER PRIMARY KEY,
    office_location TEXT NOT NULL,       -- nominal
    office_capacity INTEGER,             -- ratio
    avg_temp_celsius REAL                -- interval
);
""")

cur.execute("""
CREATE TABLE projects(
    project_id INTEGER PRIMARY KEY,
    project_name TEXT,
    start_date TEXT,
    end_date TEXT,
    budget REAL                          -- ratio
);
""")

cur.execute("""
CREATE TABLE employees(
    emp_id INTEGER PRIMARY KEY,
    first_name TEXT,
    last_name TEXT,
    email TEXT UNIQUE,                    -- nominal
    dept_id INTEGER,
    office_id INTEGER,
    job_level TEXT,                       -- ordinal
    salary REAL,                          -- ratio
    years_experience REAL,                -- ratio
    hire_date TEXT,
    is_full_time INTEGER,
    FOREIGN KEY(dept_id) REFERENCES departments(dept_id),
    FOREIGN KEY(office_id) REFERENCES offices(office_id)
);
""")

cur.execute("""
CREATE TABLE timesheets(
    emp_id INTEGER,
    week_start TEXT,
    project_id INTEGER,
    hours_worked REAL,                    -- ratio
    billable INTEGER,                     -- nominal
    PRIMARY KEY(emp_id, week_start, project_id),
    FOREIGN KEY(emp_id) REFERENCES employees(emp_id),
    FOREIGN KEY(project_id) REFERENCES projects(project_id)
);
""")

# ------------------- INSERT DEPARTMENTS -------------------
dept_names = [
    "Engineering","Human Resources","Sales","Marketing","Finance",
    "Legal","Customer Support","IT","Operations","Product"
]
for i, name in enumerate(dept_names, start=1):
    cur.execute("INSERT INTO departments VALUES (?, ?, ?)",
                (i, name, None))

dept_heads = {
    "Engineering": "Alex Morgan",
    "Finance": "Priya Patel",
    "Sales": "Daniel Chen",
    "Product": "Sara Gomez"
}
for dept, head in dept_heads.items():
    cur.execute("UPDATE departments SET dept_head=? WHERE dept_name=?",
                (head, dept))

# ------------------- INSERT OFFICES -------------------
office_data = [
    ("London - City",150,22.5),
    ("London - West",120,21.0),
    ("Manchester",100,20.0),
    ("Leeds",80,19.5),
    ("Bristol",60,21.5)
]
for i, (loc, cap, temp) in enumerate(office_data, start=1):
    cur.execute("INSERT INTO offices VALUES (?, ?, ?, ?)",
                (i, loc, cap, temp))

# ------------------- INSERT PROJECTS -------------------
num_projects = 50
base_date = datetime.date(2024, 1, 1)
for pid in range(1, num_projects + 1):
    duration_weeks = random.randint(4, 52)
    start = base_date + datetime.timedelta(days=random.randint(0, 365))
    end = start + datetime.timedelta(weeks=duration_weeks)
    pname = f"Project {pid:03d}"
    budget = round(random.uniform(5000, 250000), 2)
    cur.execute("INSERT INTO projects VALUES (?, ?, ?, ?, ?)",
                (pid, pname, start.isoformat(), end.isoformat(), budget))

# ------------------- EMPLOYEES -------------------
first_names = ["James","Oliver","Harry","Jack","George","Noah","Leo","Charlie",
               "Emily","Olivia","Amelia","Isla","Ava","Mia","Sofia","Grace"]
last_names = ["Smith","Jones","Taylor","Brown","Williams","Johnson","Jackson",
              "Lewis","Walker","White","Hall","Green","Wright","King"]

job_levels = ["Intern","Junior","Mid","Senior","Lead","Manager"]

emails = set()
num_employees = 1200

for eid in range(1, num_employees + 1):
    fn = random.choice(first_names)
    ln = random.choice(last_names)

    # Unique email
    email = f"{fn.lower()}.{ln.lower()}{eid}@example.com"

    dept_id = random.randint(1, len(dept_names))
    office_id = random.randint(1, 5)

    jl = random.choices(job_levels, weights=[5,15,40,25,10,5])[0]

    exp_map = {"Intern":0.5,"Junior":1.5,"Mid":4,"Senior":8,"Lead":11,"Manager":14}
    years_exp = round(random.normalvariate(exp_map[jl], 1.0), 1)
    if years_exp < 0:
        years_exp = 0.0

    base_salary = {"Intern":18000,"Junior":28000,"Mid":42000,"Senior":60000,"Lead":75000,"Manager":90000}[jl]
    salary = round(base_salary + years_exp*1000 + random.randint(-2000,2000), 2)

    hire_date = (datetime.date.today() - datetime.timedelta(days=random.randint(0, 15*365))).isoformat()

    full_time = random.choice([0,1])

    cur.execute("""
        INSERT INTO employees VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (eid, fn, ln, email, dept_id, office_id, jl, salary, years_exp, hire_date, full_time))

# ------------------- TIMESHEETS -------------------
start_seed_date = datetime.date(2025, 1, 1)

for eid in range(1, num_employees + 1):
    for w in range(random.randint(4, 12)):
        ws = (start_seed_date - datetime.timedelta(weeks=w)).isoformat()
        for pid in random.sample(range(1, num_projects+1), k=random.randint(1,3)):
            hours = round(random.uniform(1, 40), 1)
            billable = random.choice([0,1])
            cur.execute("""
                INSERT OR IGNORE INTO timesheets(emp_id, week_start, project_id, hours_worked, billable)
                VALUES (?, ?, ?, ?, ?)
            """, (eid, ws, pid, hours, billable))

conn.commit()
conn.close()

print("Database created:", DB_PATH)

