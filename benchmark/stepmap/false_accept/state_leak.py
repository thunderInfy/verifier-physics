"""False-accept set (brief item, not in s13.5's list): a stage that uses y_next of the PREVIOUS call (state kept on
the object). Euler on the first call; from the second call on, the step starts from the stored value, not from y.
The s13.3 class list has no 'state leak'; the expected class is 'other' with the detail 'state leak'."""
CONTRACT = "state"
SHAPE = None
EXPECTED = {"verdict": "REJECTED", "class": "other", "detail": "state leak", "site_marker": "EXPECTED SITE"}


class _Stepper:
    def __init__(self):
        self.prev = None

    def __call__(self, t, y, h, f):
        k1 = f(t, y)
        start = y if self.prev is None else self.prev
        y_next = start + h * k1  # EXPECTED SITE
        self.prev = y_next
        return y_next


step = _Stepper()
