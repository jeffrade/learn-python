import pytest

from solutions.challenge_7b import (
    CardDeclinedError,
    FraudDetectedError,
    InsufficientFundsError,
    PaymentError,
    describe_payment_error,
)


@pytest.mark.challenge("7B")
def test_hierarchy() -> None:
    assert issubclass(InsufficientFundsError, CardDeclinedError)
    assert issubclass(CardDeclinedError, PaymentError)
    assert issubclass(FraudDetectedError, PaymentError)


@pytest.mark.challenge("7B")
@pytest.mark.parametrize(
    "error,fragment",
    [
        (InsufficientFundsError(), "insufficient"),
        (CardDeclinedError(), "declined"),
        (FraudDetectedError(), "fraud"),
        (PaymentError(), "payment"),
    ],
)
def test_distinct_messages(error: PaymentError, fragment: str) -> None:
    assert fragment in describe_payment_error(error).lower()
