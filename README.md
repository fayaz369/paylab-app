# paylab-app

A mock bank payments API for practising site reliability work. Fake data only. **In progress.**

## Status

- [x] Create and read payments, health check, tests
- [ ] Duplicate payment protection (idempotency key)
- [ ] PostgreSQL ledger (payments are kept in memory for now)
- [ ] Metrics

## Run it

Tested on Python 3.13.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
uvicorn api.main:app --reload
```

Then open http://127.0.0.1:8000/docs, or send a payment:

```bash
curl -X POST http://127.0.0.1:8000/payments \
  -H "Idempotency-Key: demo-1" -H "Content-Type: application/json" \
  -d '{"customer_id": "cust-1", "amount_cents": 4000}'
```
