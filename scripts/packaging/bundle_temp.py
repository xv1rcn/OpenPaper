"""Cleanup for disposable copies of frozen application bundles."""
from contextlib import contextmanager
import shutil
import tempfile
import time


def remove_bundle(path):
    # Windows can briefly keep mapped .pyd files locked after the helper exits.
    deadline = time.monotonic() + 15
    delay = 0.1
    while True:
        try:
            shutil.rmtree(path)
            return
        except OSError as exc:
            if getattr(exc, "winerror", None) not in (5, 32, 145) or time.monotonic() >= deadline:
                raise
            time.sleep(delay)
            delay = min(1, delay * 2)


@contextmanager
def temporary_bundle(prefix):
    root = tempfile.mkdtemp(prefix=prefix)
    try:
        yield root
    finally:
        remove_bundle(root)
