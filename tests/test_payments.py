import pytest
from fastapi.testclient import TestClient

from api.main import create_app

PAYMENT = {"customer_id": "cust-1", "amount_cents": 4000}


@pytest.fixture
def client():
    return TestClient(create_app())


def test_health_check(client):
    assert client.get("/healthz").json() == {"status": "ok"}


def test_payment_is_saved_and_can_be_read_back(client):
    created = client.post("/payments", json=PAYMENT, headers={"Idempotency-Key": "a1"})
    assert created.status_code == 201
    assert created.json()["amount_cents"] == 4000
    assert client.get(f"/payments/{created.json()['id']}").json() == created.json()


@pytest.mark.parametrize("amount", [0, -100, 10.5])
def test_bad_amount_is_rejected(client, amount):
    body = {**PAYMENT, "amount_cents": amount}
    response = client.post("/payments", json=body, headers={"Idempotency-Key": "a1"})
    assert response.status_code == 422


def test_missing_idempotency_key_is_rejected(client):
    assert client.post("/payments", json=PAYMENT).status_code == 422


def test_unknown_payment_returns_404(client):
    assert client.get("/payments/nope").status_code == 404


# Delete the xfail line once Ledger.record handles repeated keys.
@pytest.mark.xfail(strict=True, reason="duplicate protection not written yet")
def test_same_key_charges_only_once(client):
    headers = {"Idempotency-Key": "a1"}
    first = client.post("/payments", json=PAYMENT, headers=headers)
    second = client.post("/payments", json=PAYMENT, headers=headers)
    assert second.json()["id"] == first.json()["id"]
    assert client.app.state.ledger.count() == 1
