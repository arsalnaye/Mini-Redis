"""
test_protocol.py

Automated pytest tests for the Mini Redis RESP protocol.
"""

from protocol import RESP


# ==========================================================
# RESP.encode()
# ==========================================================


def test_encode_simple_string():
    result = RESP.encode("OK")

    assert result == b"+OK\r\n"


def test_encode_normal_string():
    result = RESP.encode("Hello")

    assert result == b"$5\r\nHello\r\n"


def test_encode_integer():
    result = RESP.encode(100)

    assert result == b":100\r\n"


def test_encode_negative_integer():
    result = RESP.encode(-2)

    assert result == b":-2\r\n"


def test_encode_none():
    result = RESP.encode(None)

    assert result == b"$-1\r\n"


def test_encode_list():
    result = RESP.encode(
        ["SET", "name", "Alice"]
    )

    assert result == (
        b"*3\r\n"
        b"$3\r\n"
        b"SET\r\n"
        b"$4\r\n"
        b"name\r\n"
        b"$5\r\n"
        b"Alice\r\n"
    )


def test_encode_empty_list():
    result = RESP.encode([])

    assert result == b"*0\r\n"


# ==========================================================
# RESP.build_command()
# ==========================================================


def test_build_set_command():

    result = RESP.build_command(
        "SET",
        "name",
        "Alice"
    )

    assert result == (
        b"*3\r\n"
        b"$3\r\n"
        b"SET\r\n"
        b"$4\r\n"
        b"name\r\n"
        b"$5\r\n"
        b"Alice\r\n"
    )


def test_build_get_command():

    result = RESP.build_command(
        "GET",
        "name"
    )

    assert result == (
        b"*2\r\n"
        b"$3\r\n"
        b"GET\r\n"
        b"$4\r\n"
        b"name\r\n"
    )


def test_build_ping_command():

    result = RESP.build_command(
        "PING"
    )

    assert result == (
        b"*1\r\n"
        b"$4\r\n"
        b"PING\r\n"
    )


def test_build_mset_command():

    result = RESP.build_command(
        "MSET",
        "a",
        "10",
        "b",
        "20"
    )

    assert result == (
        b"*5\r\n"
        b"$4\r\n"
        b"MSET\r\n"
        b"$1\r\n"
        b"a\r\n"
        b"$2\r\n"
        b"10\r\n"
        b"$1\r\n"
        b"b\r\n"
        b"$2\r\n"
        b"20\r\n"
    )