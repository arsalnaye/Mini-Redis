"""
test_db.py

Automated tests for MiniRedisDB.
"""

import time

import pytest

from database import MiniRedisDB


@pytest.fixture
def db():
    """Create a fresh database for every test."""
    return MiniRedisDB()


# ==========================================================
# Basic String Operations
# ==========================================================


def test_set_and_get(db):
    assert db.set("name", "Arslan") == "OK"
    assert db.get("name") == "Arslan"


def test_get_missing_key(db):
    assert db.get("missing") is None


def test_delete(db):
    db.set("name", "Arslan")

    assert db.delete("name") == 1
    assert db.get("name") is None

    assert db.delete("name") == 0


# ==========================================================
# Existence
# ==========================================================


def test_exists(db):
    assert db.exists("name") == 0

    db.set("name", "Arslan")

    assert db.exists("name") == 1


# ==========================================================
# Multiple Keys
# ==========================================================


def test_mset_and_mget(db):
    result = db.mset({
        "a": "10",
        "b": "20",
        "c": "30",
    })

    assert result == "OK"

    values = db.mget([
        "a",
        "b",
        "c",
    ])

    assert values == [
        "10",
        "20",
        "30",
    ]


def test_mget_missing_key(db):
    db.set("a", "10")

    values = db.mget([
        "a",
        "missing",
    ])

    assert values == [
        "10",
        None,
    ]


# ==========================================================
# Increment / Decrement
# ==========================================================


def test_increment(db):
    db.set("count", "10")

    assert db.incr("count") == 11
    assert db.get("count") == "11"


def test_decrement(db):
    db.set("count", "10")

    assert db.decr("count") == 9
    assert db.get("count") == "9"


def test_increment_missing_key(db):
    assert db.incr("counter") == 1
    assert db.get("counter") == "1"


def test_decrement_missing_key(db):
    assert db.decr("counter") == -1
    assert db.get("counter") == "-1"


# ==========================================================
# Expiration
# ==========================================================


def test_expire(db):
    db.set("temp", "hello")

    assert db.expire("temp", 30) == 1

    ttl = db.ttl("temp")

    assert 0 < ttl <= 30


def test_ttl_without_expiration(db):
    db.set("permanent", "hello")

    assert db.ttl("permanent") == -1


def test_ttl_missing_key(db):
    assert db.ttl("missing") == -2


def test_expired_key(db):
    db.set("temp", "hello")

    assert db.expire("temp", 1) == 1

    time.sleep(1.2)

    assert db.get("temp") is None
    assert db.ttl("temp") == -2


def test_persist(db):
    db.set("temp", "hello")

    assert db.expire("temp", 30) == 1

    assert db.persist("temp") == 1

    assert db.ttl("temp") == -1

    assert db.get("temp") == "hello"


def test_persist_without_expiry(db):
    db.set("temp", "hello")

    assert db.persist("temp") == 0


# ==========================================================
# Database Operations
# ==========================================================


def test_keys(db):
    db.set("b", "2")
    db.set("a", "1")
    db.set("c", "3")

    assert db.keys() == [
        "a",
        "b",
        "c",
    ]


def test_dbsize(db):
    assert db.dbsize() == 0

    db.set("a", "1")
    db.set("b", "2")

    assert db.dbsize() == 2


def test_flushall(db):
    db.set("a", "1")
    db.set("b", "2")

    assert db.dbsize() == 2

    assert db.flushall() == "OK"

    assert db.dbsize() == 0
    assert db.get("a") is None
    assert db.get("b") is None


def test_type(db):
    assert db.type("missing") == "none"

    db.set("name", "Arslan")

    assert db.type("name") == "string"


# ==========================================================
# Expired Keys and Database Size
# ==========================================================


def test_expired_keys_removed_from_dbsize(db):
    db.set("temp", "hello")
    db.expire("temp", 1)

    time.sleep(1.2)

    assert db.dbsize() == 0


def test_expired_keys_removed_from_keys(db):
    db.set("temp", "hello")
    db.expire("temp", 1)

    time.sleep(1.2)

    assert "temp" not in db.keys()