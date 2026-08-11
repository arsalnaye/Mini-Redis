"""
test_persistence.py

Automated tests for Mini Redis AOF persistence.
"""

import os

import pytest

from persistence import AOFPersistence


@pytest.fixture
def persistence():
    """
    Use the project's configured AOF file.

    The file is cleared before and after each test so
    tests do not interfere with one another.
    """

    persistence = AOFPersistence()

    persistence.clear()

    yield persistence

    persistence.clear()


# ==========================================================
# Basic Append
# ==========================================================


def test_append(persistence):

    persistence.append(
        "SET name Arslan"
    )

    commands = persistence.load()

    assert commands == [
        "SET name Arslan"
    ]


# ==========================================================
# Multiple Commands
# ==========================================================


def test_multiple_commands(persistence):

    persistence.append(
        "SET name Arslan"
    )

    persistence.append(
        "SET city Delhi"
    )

    persistence.append(
        "INCR counter"
    )

    commands = persistence.load()

    assert commands == [
        "SET name Arslan",
        "SET city Delhi",
        "INCR counter",
    ]


# ==========================================================
# Empty AOF
# ==========================================================


def test_empty_aof(persistence):

    assert persistence.load() == []


# ==========================================================
# File Creation
# ==========================================================


def test_file_created_after_append(
    persistence
):

    persistence.append(
        "SET test value"
    )

    commands = persistence.load()

    assert commands == [
        "SET test value"
    ]


# ==========================================================
# Clear
# ==========================================================


def test_clear(persistence):

    persistence.append(
        "SET name Arslan"
    )

    assert persistence.load() != []

    persistence.clear()

    assert persistence.load() == []


# ==========================================================
# Persistence Across Instances
# ==========================================================


def test_persistence_across_instances(
    persistence
):

    persistence.append(
        "SET user Arslan"
    )

    second = AOFPersistence()

    assert second.load() == [
        "SET user Arslan"
    ]

    second.clear()


# ==========================================================
# Command Order
# ==========================================================


def test_command_order(persistence):

    commands = [
        "SET a 10",
        "SET b 20",
        "INCR a",
        "DEL b",
    ]

    for command in commands:

        persistence.append(
            command
        )

    assert persistence.load() == commands