"""
test_logger.py

Automated tests for Mini Redis logging.
"""

import logger


def test_info():
    result = logger.info("Server Starting")

    # Logger functions normally write to the log
    # and don't need to return a value.
    assert result is None


def test_server_started():
    result = logger.server_started(
        "127.0.0.1",
        6379
    )

    assert result is None


def test_client_connected():
    result = logger.client_connected(
        ("127.0.0.1", 50012)
    )

    assert result is None


def test_command():
    result = logger.command(
        "SET",
        ("127.0.0.1", 50012)
    )

    assert result is None


def test_warning():
    result = logger.warning(
        "Memory usage increasing"
    )

    assert result is None


def test_error():
    result = logger.error(
        "Example error"
    )

    assert result is None


def test_client_disconnected():
    result = logger.client_disconnected(
        ("127.0.0.1", 50012)
    )

    assert result is None


def test_server_stopped():
    result = logger.server_stopped()

    assert result is None