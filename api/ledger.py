"""In-memory ledger. Payments are lost on restart; PostgreSQL replaces this later."""

from dataclasses import dataclass
from uuid import uuid4


@dataclass(frozen=True)
class Payment:
    id: str
    customer_id: str
    amount_cents: int
    idempotency_key: str


class Ledger:
    def __init__(self) -> None:
        self._payments: dict[str, Payment] = {}

    def record(self, customer_id: str, amount_cents: int, idempotency_key: str) -> Payment:
        # TODO(fayaz): if this idempotency_key was seen before, return the first
        # payment instead of creating a second one.
        payment = Payment(str(uuid4()), customer_id, amount_cents, idempotency_key)
        self._payments[payment.id] = payment
        return payment

    def get(self, payment_id: str) -> Payment | None:
        return self._payments.get(payment_id)

    def count(self) -> int:
        return len(self._payments)
