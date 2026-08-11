"""
handlers.py

Command handlers for Mini Redis.
"""

import json

from database import MiniRedisDB
from config import SNAPSHOT_FILE


class CommandHandler:

    def __init__(self, db: MiniRedisDB):
        self.db = db

    # =====================================================
    # String Commands
    # =====================================================

    def set(self, args):

        if len(args) != 2:
            return "ERR wrong number of arguments for SET"

        return self.db.set(args[0], args[1])

    def get(self, args):

        if len(args) != 1:
            return "ERR wrong number of arguments for GET"

        value = self.db.get(args[0])

        return value

    def delete(self, args):

        if len(args) != 1:
            return "ERR wrong number of arguments for DEL"

        return self.db.delete(args[0])

    # =====================================================
    # Multiple Keys
    # =====================================================

    def mset(self, args):

        if len(args) == 0 or len(args) % 2 != 0:
            return "ERR MSET requires key value pairs"

        data = {}

        for i in range(0, len(args), 2):
            data[args[i]] = args[i + 1]

        return self.db.mset(data)

    def mget(self, args):

        if len(args) == 0:
            return "ERR MGET requires at least one key"

        return self.db.mget(args)

    # =====================================================
    # Numbers
    # =====================================================

    def incr(self, args):

        if len(args) != 1:
            return "ERR wrong number of arguments for INCR"

        try:
            return self.db.incr(args[0])

        except ValueError as e:
            return f"ERR {e}"

    def decr(self, args):

        if len(args) != 1:
            return "ERR wrong number of arguments for DECR"

        try:
            return self.db.decr(args[0])

        except ValueError as e:
            return f"ERR {e}"

    # =====================================================
    # Expiry
    # =====================================================

    def expire(self, args):

        if len(args) != 2:
            return "ERR wrong number of arguments for EXPIRE"

        try:
            seconds = int(args[1])
        except ValueError:
            return "ERR seconds must be an integer"

        return self.db.expire(args[0], seconds)

    def ttl(self, args):

        if len(args) != 1:
            return "ERR wrong number of arguments for TTL"

        return self.db.ttl(args[0])

    def persist(self, args):

        if len(args) != 1:
            return "ERR wrong number of arguments for PERSIST"

        return self.db.persist(args[0])

    # =====================================================
    # Database
    # =====================================================

    def keys(self, args):

        return self.db.keys()

    def exists(self, args):

        if len(args) != 1:
            return "ERR wrong number of arguments for EXISTS"

        return self.db.exists(args[0])

    def flushall(self, args):

        return self.db.flushall()

    def dbsize(self, args):

        return self.db.dbsize()

    def type(self, args):

        if len(args) != 1:
            return "ERR wrong number of arguments for TYPE"

        return self.db.type(args[0])

    # =====================================================
    # Utility
    # =====================================================

    def ping(self, args):

        if len(args) == 0:
            return "PONG"

        return " ".join(args)

    def echo(self, args):

        return " ".join(args)

    def info(self, args):

        data = self.db.info()

        lines = []

        for key, value in data.items():
            lines.append(f"{key}:{value}")

        return "\n".join(lines)

    def save(self, args):

        snapshot = self.db.snapshot()

        with open(SNAPSHOT_FILE, "w", encoding="utf-8") as file:

            json.dump(snapshot, file, indent=4)

        return "OK"

    def help(self, args):

        return [
            "SET key value",
            "GET key",
            "DEL key",
            "EXISTS key",
            "KEYS",
            "MSET key value ...",
            "MGET key ...",
            "INCR key",
            "DECR key",
            "EXPIRE key seconds",
            "TTL key",
            "PERSIST key",
            "TYPE key",
            "DBSIZE",
            "FLUSHALL",
            "PING",
            "ECHO text",
            "INFO",
            "SAVE",
            "HELP",
        ]