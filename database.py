"""
database.py

Core storage engine for MiniRedis.
"""

import threading
import time
from typing import Dict, Any, List


class MiniRedisDB:

    def __init__(self):
        self.store: Dict[str, Any] = {}
        self.expiry: Dict[str, float] = {}
        self.lock = threading.RLock()
        self.start_time = time.time()

    # =====================================================
    # Internal Helpers
    # =====================================================

    def _is_expired(self, key: str) -> bool:
        """
        Returns True if key has expired.
        Removes it automatically.
        """

        if key not in self.expiry:
            return False

        if time.time() >= self.expiry[key]:
            self.store.pop(key, None)
            self.expiry.pop(key, None)
            return True

        return False

    # =====================================================
    # String Commands
    # =====================================================

    def set(self, key: str, value: Any):

        with self.lock:
            self.store[key] = str(value)
            return "OK"

    def get(self, key: str):

        with self.lock:

            if self._is_expired(key):
                return None

            return self.store.get(key)

    def delete(self, key: str):

        with self.lock:

            if self._is_expired(key):
                return 0

            if key not in self.store:
                return 0

            del self.store[key]
            self.expiry.pop(key, None)

            return 1

    # =====================================================
    # Multi Key
    # =====================================================

    def mset(self, mapping: Dict[str, Any]):

        with self.lock:

            for k, v in mapping.items():
                self.store[k] = str(v)

            return "OK"

    def mget(self, keys: List[str]):

        with self.lock:

            result = []

            for key in keys:

                if self._is_expired(key):
                    result.append(None)
                else:
                    result.append(self.store.get(key))

            return result

    # =====================================================
    # Numeric
    # =====================================================

    def incr(self, key: str):

        with self.lock:

            if self._is_expired(key):
                self.store[key] = "0"

            value = int(self.store.get(key, "0"))

            value += 1

            self.store[key] = str(value)

            return value

    def decr(self, key: str):

        with self.lock:

            if self._is_expired(key):
                self.store[key] = "0"

            value = int(self.store.get(key, "0"))

            value -= 1

            self.store[key] = str(value)

            return value

    # =====================================================
    # Expiry
    # =====================================================

    def expire(self, key: str, seconds: int):

        with self.lock:

            if self._is_expired(key):
                return 0

            if key not in self.store:
                return 0

            self.expiry[key] = time.time() + int(seconds)

            return 1

    def ttl(self, key: str):

        with self.lock:

            

            if self._is_expired(key):
                return -2

            if key not in self.store:
                return -2

            if key not in self.expiry:
                return -1

            remaining = int(self.expiry[key] - time.time())

            if remaining < 0:
                self._is_expired(key)
                return -2

            return remaining

    def persist(self, key: str):

        with self.lock:

            if key not in self.store:
                return 0

            if key in self.expiry:
                del self.expiry[key]
                return 1

            return 0

    # =====================================================
    # Database
    # =====================================================

    def exists(self, key: str):

        with self.lock:

            if self._is_expired(key):
                return 0

            return int(key in self.store)

    def keys(self):

        with self.lock:

            self.cleanup_expired_keys()

            return sorted(self.store.keys())

    def flushall(self):

        with self.lock:

            self.store.clear()
            self.expiry.clear()

            return "OK"

    def dbsize(self):

        with self.lock:

            self.cleanup_expired_keys()

            return len(self.store)

    def type(self, key: str):

        with self.lock:

            if self._is_expired(key):
                return "none"

            if key not in self.store:
                return "none"

            return "string"

    # =====================================================
    # Maintenance
    # =====================================================

    def cleanup_expired_keys(self):

        with self.lock:

            expired = []

            now = time.time()

            for key, expiry in self.expiry.items():
                if now >= expiry:
                    expired.append(key)

            for key in expired:
                self.store.pop(key, None)
                self.expiry.pop(key, None)

    # =====================================================
    # Snapshot
    # =====================================================

    def snapshot(self):

        with self.lock:

            self.cleanup_expired_keys()

            return dict(self.store)

    # =====================================================
    # INFO
    # =====================================================

    def info(self):

        with self.lock:

            self.cleanup_expired_keys()

            return {
                "keys": len(self.store),
                "expires": len(self.expiry),
                "uptime": int(time.time() - self.start_time),
                "memory": len(str(self.store)),
            }