
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


# Create an isolated test database
@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


# Helper function to create an account
def create_account(client):
    response = client.post("/accounts")
    assert response.status_code == 201
    return response.json()["id"]


# Test 1: Create account
def test_create_account(client):
    response = client.post("/accounts")

    assert response.status_code == 201
    assert response.json()["balance"] == 0


# Test 2: Deposit money
def test_deposit(client):
    account_id = create_account(client)

    response = client.post(
        f"/accounts/{account_id}/deposit",
        json={"amount": 10000}
    )

    assert response.status_code == 200
    assert response.json()["balance"] == 10000


# Test 3: Successful transfer
def test_successful_transfer(client):
    sender = create_account(client)
    receiver = create_account(client)

    client.post(
        f"/accounts/{sender}/deposit",
        json={"amount": 10000}
    )

    response = client.post(
        "/transfers",
        json={
            "sender_id": sender,
            "receiver_id": receiver,
            "amount": 3000
        }
    )

    assert response.status_code == 200

    sender_balance = client.get(
        f"/accounts/{sender}/balance"
    ).json()["balance"]

    receiver_balance = client.get(
        f"/accounts/{receiver}/balance"
    ).json()["balance"]

    assert sender_balance == 7000
    assert receiver_balance == 3000

    # Verify that no money was created or lost
    assert sender_balance + receiver_balance == 10000


# Test 4: Insufficient funds
def test_insufficient_funds(client):
    sender = create_account(client)
    receiver = create_account(client)

    client.post(
        f"/accounts/{sender}/deposit",
        json={"amount": 5000}
    )

    response = client.post(
        "/transfers",
        json={
            "sender_id": sender,
            "receiver_id": receiver,
            "amount": 8000
        }
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Insufficient funds"

    sender_balance = client.get(
        f"/accounts/{sender}/balance"
    ).json()["balance"]

    receiver_balance = client.get(
        f"/accounts/{receiver}/balance"
    ).json()["balance"]

    assert sender_balance == 5000
    assert receiver_balance == 0


# Test 5: Atomic rollback
def test_transfer_rollback(client):
    sender = create_account(client)

    client.post(
        f"/accounts/{sender}/deposit",
        json={"amount": 10000}
    )

    response = client.post(
        "/transfers",
        json={
            "sender_id": sender,
            "receiver_id": 999999,
            "amount": 3000
        }
    )

    assert response.status_code == 404

    balance = client.get(
        f"/accounts/{sender}/balance"
    ).json()["balance"]

    assert balance == 10000


# Test 6: Invalid deposit amounts
@pytest.mark.parametrize("amount", [-100, 0, 10.5, "100", True])
def test_invalid_deposit(client, amount):
    account_id = create_account(client)

    response = client.post(
        f"/accounts/{account_id}/deposit",
        json={"amount": amount}
    )

    assert response.status_code == 422


# Test 7: Invalid account
def test_account_not_found(client):
    response = client.get(
        "/accounts/999999/balance"
    )

    assert response.status_code == 404


# Test 8: Self-transfer
def test_self_transfer(client):
    account_id = create_account(client)

    response = client.post(
        "/transfers",
        json={
            "sender_id": account_id,
            "receiver_id": account_id,
            "amount": 1000
        }
    )

    assert response.status_code == 422
