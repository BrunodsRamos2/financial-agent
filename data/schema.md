# Financial Agent — Database Schema

## Overview

SQLite database (`data/billing.db`) simulating a **B2B SaaS company** billing system.
~50 customers, ~60 contracts, ~300 invoices, ~600 invoice lines, ~280 transactions.

---

## Tables

### `company`
The SaaS vendor itself (single row).

| Column       | Type    | Description              |
|--------------|---------|--------------------------|
| id           | INTEGER | Primary key              |
| name         | TEXT    | Company name             |
| country      | TEXT    | Country                  |
| tax_id       | TEXT    | Tax identifier           |
| email        | TEXT    | Contact email            |
| website      | TEXT    | Website URL              |

---

### `customer`
B2B clients purchasing the SaaS.

| Column       | Type    | Description                            |
|--------------|---------|----------------------------------------|
| id           | INTEGER | Primary key                            |
| name         | TEXT    | Company name                           |
| industry     | TEXT    | Industry sector                        |
| country      | TEXT    | Country                                |
| city         | TEXT    | City                                   |
| contact_name | TEXT    | Primary contact person                 |
| contact_email| TEXT    | Contact email                          |
| phone        | TEXT    | Phone number                           |
| status       | TEXT    | `active`, `churned`, `paused`          |
| created_at   | DATE    | Customer since                         |

---

### `contract`
Contracts between the SaaS vendor and customers.

| Column        | Type    | Description                                        |
|---------------|---------|----------------------------------------------------|
| id            | INTEGER | Primary key                                        |
| customer_id   | INTEGER | FK → customer.id                                   |
| plan          | TEXT    | `starter`, `pro`, `enterprise`                     |
| status        | TEXT    | `active`, `cancelled`, `paused`                    |
| billing_cycle | TEXT    | `monthly` (all contracts in this dataset)          |
| start_date    | DATE    | Contract start                                     |
| end_date      | DATE    | Contract end (NULL if ongoing)                     |
| monthly_value | REAL    | Base monthly fee (99, 299, or 999 USD)             |

**Plan pricing:**
- `starter` → $99/month
- `pro` → $299/month
- `enterprise` → $999/month

---

### `invoice`
Monthly invoices issued per contract.

| Column       | Type    | Description                                    |
|--------------|---------|------------------------------------------------|
| id           | INTEGER | Primary key                                    |
| contract_id  | INTEGER | FK → contract.id                               |
| customer_id  | INTEGER | FK → customer.id (denormalized for easy query) |
| issue_date   | DATE    | Date invoice was issued                        |
| due_date     | DATE    | Payment due date (issue_date + 30 days)        |
| total_amount | REAL    | Sum of all line items                          |
| status       | TEXT    | `paid`, `overdue`, `pending`                   |

---

### `invoice_line`
Line items within each invoice.

| Column      | Type    | Description                                          |
|-------------|---------|------------------------------------------------------|
| id          | INTEGER | Primary key                                          |
| invoice_id  | INTEGER | FK → invoice.id                                      |
| type        | TEXT    | `subscription`, `maintenance`, `customization`       |
| description | TEXT    | Human-readable description                           |
| quantity    | REAL    | Number of units                                      |
| unit_price  | REAL    | Price per unit                                       |
| subtotal    | REAL    | quantity × unit_price                                |

**Line item types:**
- `subscription` — monthly plan fee (always present)
- `maintenance` — recurring support/maintenance (optional, ~$50–$500)
- `customization` — one-time development or configuration work (optional, ~$200–$5000)

---

### `payment`
Payment records linked to invoices.

| Column         | Type    | Description                                      |
|----------------|---------|--------------------------------------------------|
| id             | INTEGER | Primary key                                      |
| invoice_id     | INTEGER | FK → invoice.id                                  |
| customer_id    | INTEGER | FK → customer.id                                 |
| payment_date   | DATE    | Date payment was processed                       |
| amount         | REAL    | Amount paid                                      |
| payment_method | TEXT    | `credit_card`, `bank_transfer`, `boleto`         |
| status         | TEXT    | `confirmed`, `failed`, `refunded`                |

---

## Relationships

```
company
  └── (vendor context only)

customer
  └── contract (1:N)
        └── invoice (1:N)
              ├── invoice_line (1:N)
              └── payment (1:1 typically)
```

---

## Sample Query Ideas

```sql
-- Monthly Revenue
SELECT strftime('%Y-%m', issue_date) AS month, SUM(total_amount) AS revenue
FROM invoice WHERE status = 'paid'
GROUP BY month ORDER BY month;

-- Overdue invoices by customer
SELECT c.name, COUNT(*) AS overdue_count, SUM(i.total_amount) AS overdue_amount
FROM invoice i JOIN customer c ON i.customer_id = c.id
WHERE i.status = 'overdue'
GROUP BY c.id ORDER BY overdue_amount DESC;

-- Revenue by plan
SELECT ct.plan, SUM(i.total_amount) AS total
FROM invoice i JOIN contract ct ON i.contract_id = ct.id
WHERE i.status = 'paid'
GROUP BY ct.plan;

-- Customers with customization charges
SELECT DISTINCT c.name, SUM(il.subtotal) AS customization_total
FROM invoice_line il
JOIN invoice i ON il.invoice_id = i.id
JOIN customer c ON i.customer_id = c.id
WHERE il.type = 'customization'
GROUP BY c.id ORDER BY customization_total DESC;
```
