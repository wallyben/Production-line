from decimal import Decimal
from typing import Any


def normalise_amount(record: dict[str, Any]) -> dict[str, Any]:
    raw = record.get("amount", record.get("value", record.get("total", 0)))
    record["amount"] = Decimal(str(raw))
    return record


def normalise_currency(record: dict[str, Any]) -> dict[str, Any]:
    record["currency"] = str(record.get("currency", "USD")).upper()
    return record


def strip_pii(record: dict[str, Any]) -> dict[str, Any]:
    for key in ("email", "phone", "ip_address", "name"):
        record.pop(key, None)
    return record


TRANSFORM_CHAIN = [normalise_amount, normalise_currency, strip_pii]
