# Wallet API

A small Django REST API for creating accounts and moving integer-paise balances between them.

## Setup

```bash
python -m venv venv
# Windows (CMD/PowerShell):  venv\Scripts\activate
# Windows (Git Bash):        source venv/Scripts/activate
# Mac/Linux:                 source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
```

Make sure the venv is activated (you should see (venv) in the prompt) before running pip install, otherwise packages install globally.

## Run

`python manage.py runserver`

## Test

`python manage.py test`

## Endpoints

### Create an account

`POST /api/accounts/`

Request JSON:

```json
{}
```

Response JSON (`201 Created`):

```json
{"id": 1, "balance_paise": 0}
```

### Read a balance

`GET /api/accounts/1/balance/`

Request JSON: none (GET has no body).

Response JSON (`200 OK`):

```json
{"account_id": 1, "balance_paise": 0}
```

Errors: `404` if the account is missing.

### Deposit

`POST /api/accounts/1/deposit/`

Request JSON:

```json
{"amount_paise": 500}
```

Response JSON (`200 OK`):

```json
{"id": 1, "balance_paise": 500}
```

Errors: `400` for an invalid amount; `404` if the account is missing.

### Transfer

`POST /api/transfers/`

Request JSON:

```json
{"from_account": 1, "to_account": 2, "amount_paise": 300}
```

Response JSON (`200 OK`):

```json
{
  "from_account": {"id": 1, "balance_paise": 200},
  "to_account": {"id": 2, "balance_paise": 300}
}
```

Errors: `400` for an invalid amount or the same sender and recipient; `404` if either account is missing; `409` if the sender has insufficient funds.

## Design notes

- Balances are stored as integer paise, never floats.
- Transfers run inside `transaction.atomic`.
- The debit is a single conditional UPDATE (`balance >= amount`), so the balance cannot go below zero with concurrent requests; a `CheckConstraint` is the database backstop.
- Data persists in `db.sqlite3` across restarts.

## Not done

- Idempotency keys
- Concurrency test
