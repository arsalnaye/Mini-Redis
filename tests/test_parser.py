"""
test_parser.py

Automated tests for the Mini Redis command parser.
"""

import pytest

from parser import CommandParser


def test_parse_set_command():
    command, args = CommandParser.parse(
        b"SET name Arslan"
    )

    assert command == "SET"
    assert args == ["name", "Arslan"]


def test_parse_get_command():
    command, args = CommandParser.parse(
        b"GET name"
    )

    assert command == "GET"
    assert args == ["name"]


def test_parse_lowercase_command():
    command, args = CommandParser.parse(
        b"set name Arslan"
    )

    assert command == "SET"
    assert args == ["name", "Arslan"]


def test_parse_multiple_arguments():
    command, args = CommandParser.parse(
        b"MSET a 10 b 20 c 30"
    )

    assert command == "MSET"

    assert args == [
        "a",
        "10",
        "b",
        "20",
        "c",
        "30",
    ]


def test_parse_command_with_extra_spaces():
    command, args = CommandParser.parse(
        b"   SET   name   Arslan   "
    )

    assert command == "SET"
    assert args == ["name", "Arslan"]


def test_parse_ping():
    command, args = CommandParser.parse(
        b"PING"
    )

    assert command == "PING"
    assert args == []


def test_parse_echo():
    command, args = CommandParser.parse(
        b"ECHO hello world"
    )

    assert command == "ECHO"
    assert args == [
        "hello",
        "world",
    ]


def test_parse_expire():
    command, args = CommandParser.parse(
        b"EXPIRE temp 30"
    )

    assert command == "EXPIRE"
    assert args == [
        "temp",
        "30",
    ]


def test_parse_empty_command():

    with pytest.raises(ValueError):

        CommandParser.parse(
            b""
        )


def test_parse_whitespace_command():

    with pytest.raises(ValueError):

        CommandParser.parse(
            b"   "
        )


def test_parse_non_bytes():

    with pytest.raises(
        (TypeError, ValueError)
    ):

        CommandParser.parse(
            "SET name Arslan"
        )