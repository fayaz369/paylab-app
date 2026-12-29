"""Paylab payments API. Mock system, fake data only."""

from typing import Annotated

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from api.ledger import Ledger, Payment


class PaymentRequest(BaseModel):
    customer_id: str = Field(min_length=1)
    # Whole cents, because decimal fractions such as 0.1 are not exact in floats.
    amount_cents: int = Field(gt=0, strict=True)


def create_app() -> FastAPI:
    app = FastAPI(title="Paylab payments API")
    ledger = Ledger()
    app.state.ledger = ledger

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/payments", status_code=201)
    def create_payment(
        request: PaymentRequest,
        idempotency_key: Annotated[str, Header(min_length=1)],
    ) -> Payment:
        return ledger.record(request.customer_id, request.amount_cents, idempotency_key)

    @app.get("/payments/{payment_id}")
    def get_payment(payment_id: str) -> Payment:
        payment = ledger.get(payment_id)
        if payment is None:
            raise HTTPException(status_code=404, detail="payment not found")
        return payment

    return app


app = create_app()
