"""
test_handlers.py

Automated tests for MiniRedis command handlers.
"""

import pytest

from database import MiniRedisDB
from handlers import CommandHandler


@pytest.fixture
def handler():
    db = MiniRedisDB()
    return CommandHandler(db)


# ==========================================================
# String Commands
# ==========================================================


def test_set(handler):
    assert handler.set(["name", "Arslan"]) == "OK"


def test_get(handler):
    handler.set(["name", "Arslan"])

    assert handler.get(["name"]) == "Arslan"


def test_get_missing(handler):
    assert handler.get(["missing"]) is None


def test_delete(handler):
    handler.set(["name", "Arslan"])

    assert handler.delete(["name"]) == 1
    assert handler.get(["name"]) is None


# ==========================================================
# Existence / Database
# ==========================================================


def test_exists(handler):
    assert handler.exists(["name"]) == 0

    handler.set(["name", "Arslan"])

    assert handler.exists(["name"]) == 1


def test_keys(handler):
    handler.set(["b", "2"])
    handler.set(["a", "1"])

    result = handler.keys([])

    assert result == ["a", "b"]


def test_dbsize(handler):
    handler.set(["a", "1"])
    handler.set(["b", "2"])

    assert handler.dbsize([]) == 2


def test_flushall(handler):
    handler.set(["a", "1"])
    handler.set(["b", "2"])

    assert handler.flushall([]) == "OK"
    assert handler.dbsize([]) == 0


def test_type(handler):
    assert handler.type(["missing"]) == "none"

    handler.set(["name", "Arslan"])

    assert handler.type(["name"]) == "string"


# ==========================================================
# Multiple Keys
# ==========================================================


def test_mset(handler):
    assert handler.mset(
        ["a", "10", "b", "20"]
    ) == "OK"

    assert handler.get(["a"]) == "10"
    assert handler.get(["b"]) == "20"


def test_mget(handler):
    handler.mset(
        ["a", "10", "b", "20"]
    )

    result = handler.mget(
        ["a", "b"]
    )

    assert result == [
        "10",
        "20",
    ]


# ==========================================================
# Numeric Commands
# ==========================================================


def test_incr(handler):
    assert handler.incr(["counter"]) == 1
    assert handler.incr(["counter"]) == 2


def test_decr(handler):
    assert handler.decr(["counter"]) == -1
    assert handler.decr(["counter"]) == -2


def test_incr_existing(handler):
    handler.set(["counter", "10"])

    assert handler.incr(["counter"]) == 11


def test_decr_existing(handler):
    handler.set(["counter", "10"])

    assert handler.decr(["counter"]) == 9


# ==========================================================
# Expiration
# ==========================================================


def test_expire(handler):
    handler.set(["temp", "hello"])

    assert handler.expire(
        ["temp", "30"]
    ) == 1

    ttl = handler.ttl(["temp"])

    assert 0 < ttl <= 30


def test_ttl_missing(handler):
    assert handler.ttl(["missing"]) == -2


def test_persist(handler):
    handler.set(["temp", "hello"])

    handler.expire(
        ["temp", "30"]
    )

    assert handler.persist(
        ["temp"]
    ) == 1

    assert handler.ttl(
        ["temp"]
    ) == -1


# ==========================================================
# Utility Commands
# ==========================================================


def test_ping(handler):
    assert handler.ping([]) == "PONG"


def test_ping_with_message(handler):
    assert handler.ping(
        ["hello"]
    ) == "hello"


def test_echo(handler):
    assert handler.echo(
        ["hello", "world"]
    ) == "hello world"


def test_help(handler):
    result = handler.help([])

    assert isinstance(result, list)
    assert "SET key value" in result
    assert "GET key" in result


def test_info(handler):
    result = handler.info([])

    assert isinstance(result, str)
    assert "keys:" in result
    assert "expires:" in result
    assert "uptime:" in result
    assert "memory:" in result