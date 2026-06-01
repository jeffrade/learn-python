"""Challenge 7B — payment exception hierarchy and type-dispatching function.

The exception hierarchy is already defined here — do not change it:
  PaymentError (base)
  ├── CardDeclinedError
  │   └── InsufficientFundsError
  └── FraudDetectedError

Implement describe_payment_error(error) that returns a distinct string message
for each exception type, checking most-specific first.

Requirements:
- Returns a different non-empty string for each of the four types
- Most-specific type wins: InsufficientFundsError must NOT return the
  CardDeclinedError message (isinstance order matters)
- Check order must be: InsufficientFundsError → CardDeclinedError →
  FraudDetectedError → PaymentError
- Each message must contain a specific keyword (case-insensitive):
    InsufficientFundsError → "insufficient"
    CardDeclinedError      → "declined"
    FraudDetectedError     → "fraud"
    PaymentError           → "payment"
  (The example messages below already satisfy this — you can use them verbatim.)

Examples:
    describe_payment_error(InsufficientFundsError())  # e.g. "Insufficient funds"
    describe_payment_error(CardDeclinedError())        # e.g. "Card declined"
    describe_payment_error(FraudDetectedError())       # e.g. "Fraud detected"
    describe_payment_error(PaymentError())             # e.g. "Payment error"

    # InsufficientFundsError is also a CardDeclinedError — must match the more
    # specific type first:
    e = InsufficientFundsError()
    describe_payment_error(e) != describe_payment_error(CardDeclinedError())  # True

Verify: uv run pytest tests/test_challenge_7b.py
"""


class PaymentError(Exception):
    pass


class CardDeclinedError(PaymentError):
    pass


class FraudDetectedError(PaymentError):
    pass


class InsufficientFundsError(CardDeclinedError):
    pass


def describe_payment_error(error: PaymentError) -> str:
    raise NotImplementedError
