"""Time limits. The seconds of a limit are CPU seconds of this process, so that a verdict does not depend on what else runs on
the machine. This clock stands still while we wait for gcc or another child process, so there is a limit of FACTOR times as many
seconds of clock time behind each one, with a text of its own.
"""
import signal
import time
from contextlib import contextmanager

FACTOR = 10
MEANING = f"CPU seconds of this process; behind each limit there is one of {FACTOR} times as many seconds of clock time (\"clock limit\")"
TIMERS = (signal.SIGPROF, signal.ITIMER_PROF), (signal.SIGALRM, signal.ITIMER_REAL)         # CPU, clock


def late(k, what, reached="reached"):
    """The text for the CPU limit (k = 0) or the clock limit (k = 1)."""
    return f"clock limit of {what} {reached}: the machine was busy or a child process hung" if k else f"time limit of {what} {reached}"


class End:
    """The moment when `seconds` from now are over, on both clocks."""
    def __init__(self, seconds):
        self.seconds = seconds, FACTOR * seconds
        self.at = time.process_time() + seconds, time.monotonic() + FACTOR * seconds

    def left(self):
        return self.at[0] - time.process_time(), self.at[1] - time.monotonic()

    def over(self, what=""):
        """The text if one of the two is over, else None."""
        return next((late(k, f"{self.seconds[k]} s{what}") for k, x in enumerate(self.left()) if x < 0), None)


def ring(k, seconds, error):
    """Raises error() after `seconds` of the clock k."""
    def f(*_):
        raise error()
    signal.signal(TIMERS[k][0], f)
    signal.setitimer(TIMERS[k][1], max(seconds, 1e-3))


def silence():
    for _, timer in TIMERS:
        signal.setitimer(timer, 0)


@contextmanager
def limit(seconds, error):
    """Raises error(text) in the block after `seconds`. A limit around this one goes on: if it ends sooner it rings in the block,
    with its own error, and otherwise it gets back what is left of it."""
    end, old = End(seconds), {}
    try:
        for k, (sign, timer) in enumerate(TIMERS):
            outer = signal.getitimer(timer)[0]
            if not 0 < outer <= end.seconds[k]:
                old[k] = signal.getsignal(sign), outer
                ring(k, end.seconds[k], lambda k=k: error(late(k, f"{end.seconds[k]} s")))
        yield
    finally:
        for k in old:
            signal.setitimer(TIMERS[k][1], 0)
        left = end.left()
        for k, (handler, outer) in old.items():
            signal.signal(TIMERS[k][0], handler)
            if outer:
                signal.setitimer(TIMERS[k][1], max(outer - (end.seconds[k] - left[k]), 1e-3))
