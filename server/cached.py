"""A value that is fetched now and then, shared by the servers in this folder."""

from __future__ import annotations

import threading
import time


class Cached:
    """A value fetched at most once per `ttl` seconds.

    A failed fetch keeps the last good value, except where `keep_stale` is
    off (the server card would rather say offline than show old numbers).
    Failures also wait out the ttl, so a dead upstream isn't hammered.
    """

    def __init__(self, fetch, ttl: float, initial=None, keep_stale: bool = True) -> None:
        self.fetch, self.ttl, self.keep_stale = fetch, ttl, keep_stale
        self.value, self.at = initial, float("-inf")
        self.lock = threading.Lock()

    def get(self):
        with self.lock:
            if time.monotonic() - self.at >= self.ttl:
                fresh = self.fetch()
                self.at = time.monotonic()
                if fresh is not None or not self.keep_stale:
                    self.value = fresh
            return self.value
