# Wallet API

A lightweight REST API for managing digital wallet accounts and performing atomic money transfers.

## Tech Stack

- Python 3.12
- FastAPI
- SQLite
- SQLAlchemy
- Pydantic
- Pytest

## Features

- Create wallet accounts
- Deposit money
- Transfer money between accounts
- Retrieve account balances
- Integer-based monetary storage in paise
- Insufficient balance protection
- Atomic transactions and automatic rollback
- Persistent SQLite storage
- Request validation

## Installation

```bash
python -m pip install -r requirements.txt
```

## Run the Application

```bash
python -m uvicorn app.main:app --port 8001
```

Swagger documentation: http://127.0.0.1:8001/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /accounts | Create account |
| POST | /accounts/{account_id}/deposit | Deposit money |
| POST | /transfers | Transfer money |
| GET | /accounts/{account_id}/balance | Retrieve balance |

All monetary amounts are represented as integer paise. For example, 10000 paise equals ₹100.

## Run Tests

```bash
python -m pytest -v
```

Test results: 12 passed.

## Design Decisions

- Integer balances avoid floating-point precision errors.
- Conditional database updates prevent overspending.
- Debit and credit operations execute within a single database transaction.
- Separate service and schema layers improve maintainability.
- Tests use an isolated in-memory database.

## Future Improvements

I would implement idempotency keys to prevent duplicate transactions when clients retry requests. For production use, I would also consider PostgreSQL and an immutable transaction ledger.

## Limitations

Idempotency keys and automated concurrent transfer testing are not currently implemented.

## Development Approach

Built with AI-assisted development, followed by local debugging and automated test verification.
