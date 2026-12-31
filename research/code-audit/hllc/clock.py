"""Limits of time and of memory (PROPERTIES.md, "Limits of memory").

Time limits. The seconds of a limit are CPU seconds of this process, so that a verdict does not depend on what else runs on
the machine. This clock stands still while we wait for gcc or another child process, so there is a limit of FACTOR times as many
seconds of clock time behind each one, with a text of its own.

Memory. A timer looks at the resident memory of the process and raises the error of the innermost step that has a limit. One
long call into C is not interrupted; the hard limit of the kernel ends it with a MemoryError.
"""
import ctypes
import gc
import os
import resource
import signal
import time
import traceback
import weakref
from contextlib import contextmanager

FACTOR = 10
SEARCH = 3600                                    # the safety limit of a search, in CPU seconds. Proofs have limits of their own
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
    tidy()
    end, old, owner = End(seconds), {}, MEMORY.owner
    try:
        MEMORY.owner = error
        for k, (sign, timer) in enumerate(TIMERS):
            outer = signal.getitimer(timer)[0]
            if not 0 < outer <= end.seconds[k]:
                old[k] = signal.getsignal(sign), outer
                ring(k, end.seconds[k], lambda k=k: error(late(k, f"{end.seconds[k]} s")))
        yield
    finally:
        MEMORY.owner = owner
        for k in old:
            signal.setitimer(TIMERS[k][1], 0)
        left = end.left()
        for k, (handler, outer) in old.items():
            signal.signal(TIMERS[k][0], handler)
            if outer:
                signal.setitimer(TIMERS[k][1], max(outer - (end.seconds[k] - left[k]), 1e-3))


# ---------------------------------------------------------------- memory

GB = 2**30
HARD = 6                    # GB of address space for the process: four judges in 31 GB, with room for the system and compilers
SHARE = 2 / 3               # the soft limit is this part of the hard one
EVERY = 0.1                 # CPU seconds of our own code between two looks
AGAIN = 5                   # CPU seconds without a second stop, so that the first one can get out and free what it held
TICK = signal.SIGVTALRM, signal.ITIMER_VIRTUAL
PAGE = os.sysconf("SC_PAGE_SIZE")


class Full(Exception):
    """The memory limit was reached in a step that has no time limit."""


class Cache(dict):
    """A cache that is emptied, as a whole, when memory is short. What it held is computed again."""
    __hash__ = object.__hash__

    def __init__(self):
        super().__init__()
        CACHES.add(self)


class _Memory:
    soft = hard = None      # bytes
    owner = None            # makes the error of the innermost step that has a limit
    quiet = 0               # no stop before this CPU second
    after = 0               # the memory after the last time the caches were dropped
    top = 0                 # the most that a look saw since `mark`
    most = 0                # MB: the largest `peak` since `watched` began
    exact = False           # the kernel counts from `mark` on too


MEMORY, CACHES, DROP = _Memory(), weakref.WeakSet(), []      # DROP: functions that empty the caches of the modules


def resident():
    """Bytes in memory now, or None where the system does not say."""
    try:
        with open("/proc/self/statm") as f:
            return int(f.read().split()[1]) * PAGE
    except OSError:
        return None


def size(n):
    return f"{n / GB:.3g} GB"


def _look(_, frame):
    now = resident() or 0
    MEMORY.top = max(MEMORY.top, now)
    if now <= MEMORY.soft:
        MEMORY.quiet = 0
        return
    if MEMORY.owner is None or time.process_time() < MEMORY.quiet:
        return
    near = [frame]
    while near[-1].f_back and len(near) < 4:
        near.append(near[-1].f_back)
    if any(f.f_code.co_filename in (__file__, contextmanager.__code__.co_filename) for f in near):
        return              # a limit is being set or taken away: the next look will do
    MEMORY.quiet = time.process_time() + AGAIN
    error = MEMORY.owner(f"memory limit of {size(MEMORY.soft)} reached")
    error.full = True
    raise error


def allowed():
    """The hard limit that the kernel has for this process, in bytes, or None."""
    kernel = resource.getrlimit(resource.RLIMIT_AS)[0]
    return None if kernel == resource.RLIM_INFINITY else kernel


def limits():
    """For the record of a run."""
    return {"soft": size(MEMORY.soft) if resident() is not None else "none: the system does not say how much memory we have",
            "hard": size(MEMORY.hard) if MEMORY.hard else "none"}


@contextmanager
def watched(soft=None):
    """The memory is watched in the block. soft: bytes, else the part SHARE of what the kernel allows us, and of at most HARD."""
    hard = allowed()
    old = MEMORY.soft, MEMORY.hard, signal.getsignal(TICK[0]), signal.getitimer(TICK[1])
    MEMORY.soft, MEMORY.hard = soft or SHARE * min(HARD * GB, hard or HARD * GB), hard
    MEMORY.after = MEMORY.quiet = MEMORY.most = 0
    try:
        signal.signal(TICK[0], _look)
        signal.setitimer(TICK[1], EVERY, EVERY)
        yield
    finally:
        signal.setitimer(TICK[1], 0)
        MEMORY.soft, MEMORY.hard = old[:2]
        signal.signal(TICK[0], old[2])
        signal.setitimer(TICK[1], *old[3])


def cap():
    """The hard limit, in the kernel, for this process and its children, unless there is a smaller one already."""
    soft, most = resource.getrlimit(resource.RLIMIT_AS)
    if soft == resource.RLIM_INFINITY or soft > HARD * GB:
        resource.setrlimit(resource.RLIMIT_AS, (HARD * GB, most))


@contextmanager
def guard(error=Full):
    """A step with a memory limit and no time limit: error(text) is raised in the block."""
    tidy()
    owner, MEMORY.owner = MEMORY.owner, error
    try:
        yield
    finally:
        MEMORY.owner = owner


def stopped(e):
    """The text if the memory limit raised e, else None. In that case all that the stopped step held is freed first."""
    if not (isinstance(e, MemoryError) or getattr(e, "full", False)):
        return None
    if isinstance(e, MemoryError):
        text = f"memory limit of {size(MEMORY.hard)} reached: an allocation failed" if MEMORY.hard else "memory limit of the system reached: an allocation failed"
    else:
        text = str(e)
    owner, MEMORY.owner, seen = MEMORY.owner, None, set()
    try:
        while e is not None and id(e) not in seen:
            seen.add(id(e))
            traceback.clear_frames(e.__traceback__)          # frames that still run are left alone
            e = e.__cause__ or e.__context__
        drop()
    finally:
        MEMORY.owner, MEMORY.quiet = owner, time.process_time() + 1
    return text


def said(e):
    """For the reason of a step that e stopped: the text of the memory limit (what the step held is then freed), else the error."""
    return stopped(e) or f"{type(e).__name__}: {e}"


def drop():
    """Empties every cache, each as a whole, and gives free memory back to the system."""
    for cache in list(CACHES):
        cache.clear()
    for f in DROP:
        f()
    gc.collect()
    try:
        ctypes.CDLL(None).malloc_trim(0)
    except (OSError, AttributeError):
        pass                # another C library
    MEMORY.after = resident() or 0


def tidy():
    """Before a step begins: the caches are dropped if much memory is in use, more than was left when they were dropped last."""
    if MEMORY.soft and (now := resident() or 0) > MEMORY.soft / 2 and now > 1.25 * MEMORY.after:
        owner, MEMORY.owner = MEMORY.owner, None
        try:
            drop()
        finally:
            MEMORY.owner = owner


def mark():
    """From here on `peak` counts anew."""
    peak()
    MEMORY.top = resident() or 0
    try:
        with open("/proc/self/clear_refs", "w") as f:
            f.write("5")
        MEMORY.exact = True
    except OSError:
        MEMORY.exact = False


def peak():
    """MB: the most resident memory since `mark`, from the kernel; what the looks saw if it cannot be asked anew."""
    top = max(MEMORY.top, resident() or 0)
    if MEMORY.exact:
        try:
            with open("/proc/self/status") as f:
                top = max(top, *(int(x.split()[1]) * 1024 for x in f if x.startswith("VmHWM")))
        except (OSError, TypeError):
            pass
    MEMORY.most = max(MEMORY.most, round(top / 2**20))
    return round(top / 2**20)
