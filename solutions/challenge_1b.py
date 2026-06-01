"""Challenge 1B — safe_append without the mutable-default-argument bug.

Implement safe_append(val, lst=None) that appends val to lst and returns it.
Using a mutable default (lst=[]) is a Python gotcha: the same list object is
shared across all calls. The fix is to use None as the sentinel and create a
fresh list inside the function body.

Requirements:
- safe_append(val) with no lst argument must create a new independent list each call
- safe_append(val, existing) appends to the provided list and returns it
- Three consecutive calls with no lst must produce three separate single-element lists

Examples:
    safe_append(1)        # [1]
    safe_append(2)        # [2]  (NOT [1, 2] — independent list)
    safe_append(3)        # [3]  (NOT [1, 2, 3])

    lst = [10, 20]
    safe_append(30, lst)  # [10, 20, 30]

Verify: uv run pytest tests/test_challenge_1b.py
"""


def safe_append(val: object, lst: list[object] | None = None) -> list[object]:
    raise NotImplementedError
