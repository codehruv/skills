# Tool library: architecture

## System context

| Element | Type | Description |
|---|---|---|
| Member | Person | Borrows and returns tools |
| Desk volunteer | Person | Checks tools in and approves new members |
| Tool library | Software system | The system in scope. Tracks who has which tool |
| Payment provider | Software system | Takes deposits by card |

| From | To | Description |
|---|---|---|
| Member | Tool library | Reserves a tool using |
| Desk volunteer | Tool library | Records returns using |
| Tool library | Payment provider | Holds and releases deposits using |

Key: each row is a one-way relationship, from the one that starts it.

## Containers

| Element | Technology | Responsibility |
|---|---|---|
| Web app | React | Lets members and volunteers do everything |
| Loans API | FastAPI | Decides who may borrow what |
| Loan store | PostgreSQL | Owns loans, members and tools |

| From | To | Description | Technology |
|---|---|---|---|
| Member | Web app | Reserves a tool using | HTTPS |
| Desk volunteer | Web app | Records returns using | HTTPS |
| Web app | Loans API | Reserves and returns tools using | HTTPS, JSON |
| Loans API | Loan store | Reads and writes loans in | SQL |
| Loans API | Payment provider | Holds deposits using | HTTPS |

Key: each row is a one-way relationship, from the one that starts it.

## Open questions

### How long do we hold a deposit?
Owner: Tomas
