import pytest

from solutions.challenge_4a import BankAccount


@pytest.mark.challenge("4A")
def test_deposit_and_withdraw() -> None:
    acc = BankAccount("Ann")
    acc.deposit(100.0)
    assert acc.balance == 100.0
    acc.withdraw(40.0)
    assert acc.balance == 60.0


@pytest.mark.challenge("4A")
def test_overdraft_raises() -> None:
    acc = BankAccount("Ann", 10.0)
    with pytest.raises(ValueError):
        acc.withdraw(50.0)
