from decimal import Decimal
from typing import Any

from app.revenue.rules import Rule


def calculate_revenue(
    amount: Decimal,
    currency: str,
    metadata: dict[str, Any],
    rules: list[Rule],
) -> tuple[Decimal, str]:
    """Return (final_amount, rule_name_applied)."""
    record_data = {"currency": currency, **metadata}

    for rule in rules:
        if rule.matches(record_data):
            return amount * rule.multiplier, rule.name

    return amount, "default"
