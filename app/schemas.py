
from pydantic import BaseModel, Field, ConfigDict, model_validator

MAX_INTEGER = 2**63 - 1


# Account response
class AccountResponse(BaseModel):
    id: int
    balance: int

    model_config = ConfigDict(from_attributes=True)


# Deposit request
class DepositRequest(BaseModel):
    amount: int = Field(
        gt=0,
        le=MAX_INTEGER,
        strict=True,
        description="Deposit amount in paise"
    )


# Transfer request
class TransferRequest(BaseModel):
    sender_id: int = Field(gt=0, le=MAX_INTEGER, strict=True)
    receiver_id: int = Field(gt=0, le=MAX_INTEGER, strict=True)
    amount: int = Field(gt=0, le=MAX_INTEGER, strict=True)

    @model_validator(mode="after")
    def validate_accounts(self):
        if self.sender_id == self.receiver_id:
            raise ValueError(
                "Sender and receiver cannot be the same account"
            )
        return self


# Transfer response
class TransferResponse(BaseModel):
    sender_id: int
    receiver_id: int
    amount: int
    sender_balance: int
    receiver_balance: int
