"""Challenge 4A — BankAccount dataclass with deposit and overdraft-protected withdraw.

Use @dataclass to model a BankAccount with owner (str) and balance (float, default 0.0).
Implement deposit(amount) and withdraw(amount) methods.

Requirements:
- deposit(amount) adds amount to balance (no validation required)
- withdraw(amount) subtracts amount from balance
- withdraw raises ValueError if amount > balance (overdraft)
- @dataclass auto-generates __init__, __repr__, __eq__ from the field annotations

Examples:
    acc = BankAccount("Alice")
    acc.balance           # 0.0
    acc.deposit(100.0)
    acc.balance           # 100.0
    acc.withdraw(40.0)
    acc.balance           # 60.0
    acc.withdraw(999.0)   # raises ValueError

Verify: uv run pytest tests/test_challenge_4a.py
"""

from dataclasses import dataclass


@dataclass
class BankAccount:
    owner: str
    balance: float = 0.0

    def deposit(self, amount: float) -> None:
        raise NotImplementedError

    def withdraw(self, amount: float) -> None:
        raise NotImplementedError
