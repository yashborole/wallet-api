
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, Path, status
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app import services
from app.schemas import (
    AccountResponse,
    DepositRequest,
    TransferRequest,
    TransferResponse,
    MAX_INTEGER
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Wallet API",
    version="1.0.0",
    lifespan=lifespan
)


@app.post(
    "/accounts",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED
)
def create_account(db: Session = Depends(get_db)):
    return services.create_account(db)


@app.post(
    "/accounts/{account_id}/deposit",
    response_model=AccountResponse
)
def deposit(
    request: DepositRequest,
    account_id: int = Path(gt=0, le=MAX_INTEGER),
    db: Session = Depends(get_db)
):
    return services.deposit(db, account_id, request.amount)


@app.post(
    "/transfers",
    response_model=TransferResponse
)
def transfer(
    request: TransferRequest,
    db: Session = Depends(get_db)
):
    return services.transfer(
        db,
        request.sender_id,
        request.receiver_id,
        request.amount
    )


@app.get(
    "/accounts/{account_id}/balance",
    response_model=AccountResponse
)
def get_balance(
    account_id: int = Path(gt=0, le=MAX_INTEGER),
    db: Session = Depends(get_db)
):
    return services.get_balance(db, account_id)
