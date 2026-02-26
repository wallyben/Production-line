from decimal import Decimal

from app.revenue.calculator import calculate_revenue
from app.revenue.rules import Rule


def _rules() -> list[Rule]:
    return [
        Rule("usd_boost", {"currency": "USD"}, Decimal("1.1")),
        Rule("eur_boost", {"currency": "EUR"}, Decimal("1.15")),
    ]


def test_usd_rule_applied():
    amount, rule = calculate_revenue(Decimal("100"), "USD", {}, _rules())
    assert amount == Decimal("110")
    assert rule == "usd_boost"


def test_eur_rule_applied():
    amount, rule = calculate_revenue(Decimal("100"), "EUR", {}, _rules())
    assert amount == Decimal("115")
    assert rule == "eur_boost"


def test_no_matching_rule_returns_default():
    amount, rule = calculate_revenue(Decimal("50"), "GBP", {}, _rules())
    assert amount == Decimal("50")
    assert rule == "default"


def test_zero_amount_passthrough():
    amount, _ = calculate_revenue(Decimal("0"), "USD", {}, _rules())
    assert amount == Decimal("0")
