"""
Seed script for billing.db — B2B SaaS billing demo database.
Generates ~50 customers, ~60 contracts, ~300 invoices, ~600 invoice lines, ~280 transactions.
"""

import sqlite3
import random
from datetime import date, timedelta

DB_PATH = "billing.db"
random.seed(42)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def rand_date(start: date, end: date) -> date:
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))

# ---------------------------------------------------------------------------
# Data pools
# ---------------------------------------------------------------------------

INDUSTRIES = ["Finance", "Healthcare", "Retail", "Logistics", "Education",
              "Manufacturing", "Real Estate", "Technology", "Legal", "Media"]

COUNTRIES = ["Brazil", "USA", "Germany", "Mexico", "Argentina",
             "Colombia", "Portugal", "Spain", "Chile", "Canada"]

CITIES = {
    "Brazil": ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba"],
    "USA": ["New York", "San Francisco", "Austin", "Chicago"],
    "Germany": ["Berlin", "Munich", "Hamburg", "Frankfurt"],
    "Mexico": ["Mexico City", "Monterrey", "Guadalajara"],
    "Argentina": ["Buenos Aires", "Córdoba", "Rosario"],
    "Colombia": ["Bogotá", "Medellín", "Cali"],
    "Portugal": ["Lisbon", "Porto"],
    "Spain": ["Madrid", "Barcelona", "Valencia"],
    "Chile": ["Santiago", "Valparaíso"],
    "Canada": ["Toronto", "Vancouver", "Montreal"],
}

FIRST_NAMES = ["Ana", "Carlos", "Maria", "João", "Fernanda", "Pedro", "Juliana",
               "Rafael", "Camila", "Lucas", "Beatriz", "Gustavo", "Larissa",
               "Felipe", "Patricia", "Diego", "Amanda", "Bruno", "Vanessa", "Thiago"]

LAST_NAMES = ["Silva", "Santos", "Oliveira", "Souza", "Rodrigues", "Ferreira",
              "Alves", "Pereira", "Lima", "Costa", "Carvalho", "Martins",
              "Araújo", "Melo", "Barbosa", "Ribeiro", "Gomes", "Rocha", "Nunes", "Cruz"]

COMPANY_SUFFIXES = ["S.A.", "Ltda.", "Inc.", "Corp.", "GmbH", "S.L.", "S.A.S.", "LLC"]

PLANS = {
    "starter": 99.0,
    "pro": 299.0,
    "enterprise": 999.0,
}

PAYMENT_METHODS = ["credit_card", "bank_transfer", "boleto"]

MAINTENANCE_DESCRIPTIONS = [
    "Monthly technical support package",
    "SLA monitoring and incident response",
    "Dedicated support hours",
    "Infrastructure maintenance",
    "Security patching and updates",
]

CUSTOMIZATION_DESCRIPTIONS = [
    "Custom dashboard development",
    "API integration with ERP",
    "White-label branding setup",
    "Custom report configuration",
    "Single sign-on (SSO) integration",
    "Data migration service",
    "Custom workflow automation",
    "Webhook and webhook handler setup",
]

# ---------------------------------------------------------------------------
# Build data
# ---------------------------------------------------------------------------

def make_company():
    return (1, "NovaTech Solutions", "Brazil", "12.345.678/0001-90",
            "billing@novatech.io", "https://novatech.io")


def make_customers(n=50):
    customers = []
    used_names = set()
    statuses = ["active"] * 38 + ["churned"] * 8 + ["paused"] * 4
    random.shuffle(statuses)
    for i in range(1, n + 1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        contact = f"{first} {last}"
        country = random.choice(COUNTRIES)
        city = random.choice(CITIES[country])
        # Company name
        while True:
            suffix = random.choice(COMPANY_SUFFIXES)
            name = f"{last} & {random.choice(LAST_NAMES)} {suffix}"
            if name not in used_names:
                used_names.add(name)
                break
        email = f"{first.lower()}.{last.lower()}@{last.lower().replace(' ', '')}.com"
        phone = f"+55 11 9{random.randint(1000,9999)}-{random.randint(1000,9999)}"
        industry = random.choice(INDUSTRIES)
        status = statuses[i - 1]
        created_at = rand_date(date(2021, 1, 1), date(2023, 6, 1))
        customers.append((i, name, industry, country, city, contact, email, phone, status, created_at))
    return customers


def make_contracts(customers):
    contracts = []
    cid = 1
    plan_weights = ["starter"] * 20 + ["pro"] * 20 + ["enterprise"] * 10
    for customer in customers:
        cust_id, _, _, _, _, _, _, _, cust_status, created_at = customer
        # 1 or 2 contracts per customer
        n_contracts = 1 if random.random() < 0.75 else 2
        for _ in range(n_contracts):
            plan = random.choice(plan_weights)
            start = rand_date(created_at, created_at + timedelta(days=90))
            if cust_status == "churned":
                status = "cancelled"
                end_date = rand_date(start + timedelta(days=180), date(2024, 6, 1))
            elif cust_status == "paused":
                status = "paused"
                end_date = None
            else:
                status = "active"
                end_date = None
            contracts.append((cid, cust_id, plan, status, "monthly",
                               start, end_date, PLANS[plan]))
            cid += 1
    return contracts


def make_invoices_and_lines_and_transactions(contracts):
    invoices = []
    lines = []
    transactions = []
    inv_id = 1
    line_id = 1
    txn_id = 1

    today = date(2025, 3, 1)

    for contract in contracts:
        c_id, cust_id, plan, c_status, _, start_date, end_date, monthly_value = contract
        # Generate monthly invoices from start to end (or today)
        bill_end = end_date if end_date else today
        if isinstance(start_date, str):
            start_date = date.fromisoformat(start_date)
        if isinstance(bill_end, str):
            bill_end = date.fromisoformat(bill_end)

        current = date(start_date.year, start_date.month, 1) + timedelta(days=32)
        current = current.replace(day=1)

        while current <= bill_end:
            issue = current
            due = issue + timedelta(days=30)

            # Determine invoice status
            if due < today:
                inv_status = "paid" if random.random() < 0.88 else "overdue"
            else:
                inv_status = "pending"

            # Lines
            inv_lines = []

            # 1. Subscription line (always)
            inv_lines.append((line_id, inv_id, "subscription",
                               f"{plan.capitalize()} plan — {issue.strftime('%B %Y')}",
                               1, monthly_value, monthly_value))
            line_id += 1

            # 2. Maintenance line (60% chance)
            if random.random() < 0.6:
                maint_price = random.choice([50, 100, 150, 200, 300, 500])
                inv_lines.append((line_id, inv_id, "maintenance",
                                   random.choice(MAINTENANCE_DESCRIPTIONS),
                                   1, maint_price, maint_price))
                line_id += 1

            # 3. Customization line (15% chance)
            if random.random() < 0.15:
                custom_price = random.choice([200, 500, 800, 1000, 1500, 2000, 3000, 5000])
                qty = random.choice([1, 1, 1, 2])
                inv_lines.append((line_id, inv_id, "customization",
                                   random.choice(CUSTOMIZATION_DESCRIPTIONS),
                                   qty, custom_price, qty * custom_price))
                line_id += 1

            total = sum(l[6] for l in inv_lines)
            current_inv_id = inv_id
            invoices.append((current_inv_id, c_id, cust_id, issue, due, total, inv_status))
            lines.extend(inv_lines)
            inv_id += 1

            # Transaction
            if inv_status == "paid":
                pay_date = issue + timedelta(days=random.randint(1, 30))
                method = random.choice(PAYMENT_METHODS)
                txn_status = "confirmed" if random.random() < 0.97 else "refunded"
                transactions.append((txn_id, current_inv_id, cust_id, pay_date, total, method, txn_status))
                txn_id += 1
            elif inv_status == "overdue":
                # Sometimes there's a failed attempt
                if random.random() < 0.4:
                    pay_date = due + timedelta(days=random.randint(1, 10))
                    method = random.choice(PAYMENT_METHODS)
                    transactions.append((txn_id, current_inv_id, cust_id, pay_date, total, method, "failed"))
                    txn_id += 1

            # Advance one month
            next_month = current.month % 12 + 1
            next_year = current.year + (1 if current.month == 12 else 0)
            current = current.replace(year=next_year, month=next_month, day=1)

    return invoices, lines, transactions


# ---------------------------------------------------------------------------
# Create DB
# ---------------------------------------------------------------------------

def create_schema(conn):
    conn.executescript("""
    PRAGMA foreign_keys = ON;

    CREATE TABLE IF NOT EXISTS company (
        id      INTEGER PRIMARY KEY,
        name    TEXT NOT NULL,
        country TEXT,
        tax_id  TEXT,
        email   TEXT,
        website TEXT
    );

    CREATE TABLE IF NOT EXISTS customer (
        id            INTEGER PRIMARY KEY,
        name          TEXT NOT NULL,
        industry      TEXT,
        country       TEXT,
        city          TEXT,
        contact_name  TEXT,
        contact_email TEXT,
        phone         TEXT,
        status        TEXT CHECK(status IN ('active','churned','paused')),
        created_at    DATE
    );

    CREATE TABLE IF NOT EXISTS contract (
        id            INTEGER PRIMARY KEY,
        customer_id   INTEGER REFERENCES customer(id),
        plan          TEXT CHECK(plan IN ('starter','pro','enterprise')),
        status        TEXT CHECK(status IN ('active','cancelled','paused')),
        billing_cycle TEXT DEFAULT 'monthly',
        start_date    DATE,
        end_date      DATE,
        monthly_value REAL
    );

    CREATE TABLE IF NOT EXISTS invoice (
        id           INTEGER PRIMARY KEY,
        contract_id  INTEGER REFERENCES contract(id),
        customer_id  INTEGER REFERENCES customer(id),
        issue_date   DATE,
        due_date     DATE,
        total_amount REAL,
        status       TEXT CHECK(status IN ('paid','overdue','pending'))
    );

    CREATE TABLE IF NOT EXISTS invoice_line (
        id          INTEGER PRIMARY KEY,
        invoice_id  INTEGER REFERENCES invoice(id),
        type        TEXT CHECK(type IN ('subscription','maintenance','customization')),
        description TEXT,
        quantity    REAL,
        unit_price  REAL,
        subtotal    REAL
    );

    CREATE TABLE IF NOT EXISTS payment (
        id             INTEGER PRIMARY KEY,
        invoice_id     INTEGER REFERENCES invoice(id),
        customer_id    INTEGER REFERENCES customer(id),
        payment_date   DATE,
        amount         REAL,
        payment_method TEXT CHECK(payment_method IN ('credit_card','bank_transfer','boleto')),
        status         TEXT CHECK(status IN ('confirmed','failed','refunded'))
    );
    """)


def _to_str(v):
    """Convert date objects to ISO strings for sqlite3 compatibility."""
    if hasattr(v, 'isoformat'):
        return v.isoformat()
    return v


def _fix(rows):
    return [tuple(_to_str(v) for v in row) for row in rows]


def seed(conn, company, customers, contracts, invoices, lines, transactions):
    conn.execute("INSERT INTO company VALUES (?,?,?,?,?,?)", company)
    conn.executemany("INSERT INTO customer VALUES (?,?,?,?,?,?,?,?,?,?)", _fix(customers))
    conn.executemany("INSERT INTO contract VALUES (?,?,?,?,?,?,?,?)", _fix(contracts))
    conn.executemany("INSERT INTO invoice VALUES (?,?,?,?,?,?,?)", _fix(invoices))
    conn.executemany("INSERT INTO invoice_line VALUES (?,?,?,?,?,?,?)", _fix(lines))
    conn.executemany("INSERT INTO payment VALUES (?,?,?,?,?,?,?)", _fix(transactions))
    conn.commit()


def print_summary(conn):
    tables = ["company", "customer", "contract", "invoice", "invoice_line", "payment"]
    print("\n=== Database Summary ===")
    for t in tables:
        count = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"  {t:<15} {count:>5} rows")
    print()


if __name__ == "__main__":
    import os
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)

    create_schema(conn)

    company = make_company()
    customers = make_customers(50)
    contracts = make_contracts(customers)
    invoices, lines, transactions = make_invoices_and_lines_and_transactions(contracts)
    seed(conn, company, customers, contracts, invoices, lines, transactions)

    print_summary(conn)
    conn.close()
    print(f"Database created: {DB_PATH}")
