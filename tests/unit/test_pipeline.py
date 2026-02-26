from decimal import Decimal

import pytest

from app.processing.transforms import normalise_amount, normalise_currency, strip_pii
from app.processing.validators import ValidatedRecord


def test_normalise_amount_from_amount_key():
    result = normalise_amount({"amount": "12.50"})
    assert result["amount"] == Decimal("12.50")


def test_normalise_amount_from_value_key():
    result = normalise_amount({"value": 5})
    assert result["amount"] == Decimal("5")


def test_normalise_currency_uppercase():
    result = normalise_currency({"currency": "eur"})
    assert result["currency"] == "EUR"


def test_normalise_currency_default():
    result = normalise_currency({})
    assert result["currency"] == "USD"


def test_strip_pii_removes_fields():
    data = {"email": "a@b.com", "phone": "123", "amount": Decimal("1")}
    result = strip_pii(data)
    assert "email" not in result
    assert "phone" not in result
    assert result["amount"] == Decimal("1")


def test_validated_record_rejects_zero_amount():
    with pytest.raises(Exception):
        ValidatedRecord(source="s", source_id="id1", amount=Decimal("0"))


def test_validated_record_rejects_empty_source_id():
    with pytest.raises(Exception):
        ValidatedRecord(source="s", source_id="   ", amount=Decimal("1"))


def test_validated_record_accepts_valid():
    r = ValidatedRecord(source="s", source_id="id1", amount=Decimal("9.99"))
    assert r.currency == "USD"
