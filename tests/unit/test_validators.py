from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.processing.validators import ValidatedRecord


def test_valid_record():
    r = ValidatedRecord(source="test", source_id="abc123", amount=Decimal("99.99"), currency="USD")
    assert r.amount == Decimal("99.99")


def test_negative_amount_rejected():
    with pytest.raises(ValidationError):
        ValidatedRecord(source="test", source_id="abc123", amount=Decimal("-1"))


def test_empty_source_id_rejected():
    with pytest.raises(ValidationError):
        ValidatedRecord(source="test", source_id="", amount=Decimal("1"))


def test_whitespace_source_id_rejected():
    with pytest.raises(ValidationError):
        ValidatedRecord(source="test", source_id="   ", amount=Decimal("1"))


def test_default_currency():
    r = ValidatedRecord(source="test", source_id="id1", amount=Decimal("1"))
    assert r.currency == "USD"
