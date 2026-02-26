from decimal import Decimal
from typing import Any

from pydantic import BaseModel, field_validator


class ValidatedRecord(BaseModel):
    source: str
    source_id: str
    amount: Decimal
    currency: str = "USD"
    metadata: dict[str, Any] = {}

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("amount must be > 0")
        return v

    @field_validator("source_id")
    @classmethod
    def source_id_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("source_id cannot be empty")
        return v
