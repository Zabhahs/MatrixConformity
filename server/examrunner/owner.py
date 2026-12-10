"""Owner access: a passphrase sign-in for early testing, before Google and Apple credentials exist.

Enabled only when MC_OWNER_PASS_HASH holds a hash made by `python -m examrunner owner-hash`:
    pbkdf2_sha256$<iterations>$<salt, base64>$<hash, base64>
The passphrase itself is never stored or logged. The check runs PBKDF2 and compares in constant
time (hmac.compare_digest); attempts are rate-limited per client address and overall.
"""
import base64
import hashlib
import hmac
import os
import threading
import time

ALGO = "pbkdf2_sha256"
ITERATIONS = 600_000


def _b64(b):
    return base64.b64encode(b).decode("ascii")


def make_hash(passphrase, iterations=ITERATIONS, salt=None):
    salt = salt or os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", passphrase.encode("utf-8"), salt, iterations)
    return "%s$%d$%s$%s" % (ALGO, iterations, _b64(salt), _b64(dk))


class BadHash(ValueError):
    pass


def parse(stored):
    try:
        algo, it, salt, dk = stored.strip().split("$")
        if algo != ALGO:
            raise ValueError(algo)
        return int(it), base64.b64decode(salt), base64.b64decode(dk)
    except Exception:
        raise BadHash("MC_OWNER_PASS_HASH is not a %s$iterations$salt$hash value "
                      "(make one with: python -m examrunner owner-hash)" % ALGO)


def verify(passphrase, stored):
    it, salt, want = parse(stored)
    got = hashlib.pbkdf2_hmac("sha256", str(passphrase).encode("utf-8"), salt, it)
    return hmac.compare_digest(got, want)


class RateLimiter:
    """At most `limit` attempts per `window` seconds for one client, and 4 x limit overall."""

    def __init__(self, limit=5, window=900, clock=time.monotonic):
        self.limit, self.window, self.clock = limit, window, clock
        self.hits = {}
        self.lock = threading.Lock()

    def _prune(self, key, now):
        q = [t for t in self.hits.get(key, ()) if now - t < self.window]
        self.hits[key] = q
        return q

    def check(self, client):
        """-> seconds to wait (0: go ahead, and the attempt is counted)."""
        now = self.clock()
        with self.lock:
            for key, lim in ((("client", client), self.limit), (("all",), self.limit * 4)):
                q = self._prune(key, now)
                if len(q) >= lim:
                    return max(1, int(self.window - (now - q[0])) + 1)
            for key in (("client", client), ("all",)):
                self.hits[key].append(now)
            return 0
