
from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models import Account
from app.schemas import MAX_INTEGER


# Create a new wallet account
def create_account(db: Session):
    with db.begin():
        account = Account(balance=0)
        db.add(account)
        db.flush()

    return account


# Retrieve account balance
def get_balance(db: Session, account_id: int):
    account = db.get(Account, account_id)

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    return account


# Deposit money
def deposit(db: Session, account_id: int, amount: int):
    with db.begin():

        result = db.execute(
            update(Account)
            .where(
                Account.id == account_id,
                Account.balance <= MAX_INTEGER - amount
            )
            .values(balance=Account.balance + amount)
        )

        if result.rowcount == 0:
            if db.get(Account, account_id) is None:
                raise HTTPException(
                    status_code=404,
                    detail="Account not found"
                )

            raise HTTPException(
                status_code=409,
                detail="Maximum balance exceeded"
            )

        account = db.get(Account, account_id)

    return account


# Transfer money between two accounts
def transfer(
    db: Session,
    sender_id: int,
    receiver_id: int,
    amount: int
):
    with db.begin():

        # Debit sender only if sufficient balance exists
        debit = db.execute(
            update(Account)
            .where(
                Account.id == sender_id,
                Account.balance >= amount
            )
            .values(balance=Account.balance - amount)
        )

        if debit.rowcount == 0:
            if db.get(Account, sender_id) is None:
                raise HTTPException(
                    status_code=404,
                    detail="Sender account not found"
                )

            raise HTTPException(
                status_code=409,
                detail="Insufficient funds"
            )

        # Credit receiver
        credit = db.execute(
            update(Account)
            .where(
                Account.id == receiver_id,
                Account.balance <= MAX_INTEGER - amount
            )
            .values(balance=Account.balance + amount)
        )

        if credit.rowcount == 0:
            if db.get(Account, receiver_id) is None:
                raise HTTPException(
                    status_code=404,
                    detail="Receiver account not found"
                )

            raise HTTPException(
                status_code=409,
                detail="Receiver balance limit exceeded"
            )

        sender = db.get(Account, sender_id)
        receiver = db.get(Account, receiver_id)

        response = {
            "sender_id": sender_id,
            "receiver_id": receiver_id,
            "amount": amount,
            "sender_balance": sender.balance,
            "receiver_balance": receiver.balance
        }

    return response
