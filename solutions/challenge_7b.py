"""Module 7B — payment exception hierarchy + dispatcher.

Hierarchy: PaymentError > CardDeclinedError > InsufficientFundsError;
           PaymentError > FraudDetectedError.
describe_payment_error returns a distinct message per type, most-specific first.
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
