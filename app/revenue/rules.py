from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml


class Rule:
    def __init__(self, name: str, condition: dict[str, Any], multiplier: Decimal) -> None:
        self.name = name
        self.condition = condition
        self.multiplier = multiplier

    def matches(self, record_data: dict[str, Any]) -> bool:
        for key, value in self.condition.items():
            if record_data.get(key) != value:
                return False
        return True


def load_rules(path: Path | None = None) -> list[Rule]:
    rules_path = path or Path("config/rules.yaml")
    with open(rules_path) as f:
        raw = yaml.safe_load(f)
    return [
        Rule(
            name=r["name"],
            condition=r.get("condition", {}),
            multiplier=Decimal(str(r.get("multiplier", 1))),
        )
        for r in raw.get("rules", [])
    ]
