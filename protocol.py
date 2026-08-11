"""
protocol.py

RESP (Redis Serialization Protocol)

Supported RESP Types

Simple String
    +OK

Error
    -ERR message

Integer
    :100

Bulk String
    $5
    Hello

Null Bulk String
    $-1

Array
    *3
    $3
    SET
    $4
    name
    $5
    Alice
"""

from typing import Any


class RESP:

    CRLF = "\r\n"

    # ---------------------------------------------------
    # ENCODERS
    # ---------------------------------------------------

    @staticmethod
    def simple_string(message: str) -> bytes:
        return f"+{message}{RESP.CRLF}".encode()

    @staticmethod
    def error(message: str) -> bytes:
        return f"-{message}{RESP.CRLF}".encode()

    @staticmethod
    def integer(value: int) -> bytes:
        return f":{value}{RESP.CRLF}".encode()

    @staticmethod
    def bulk_string(value) -> bytes:

        if value is None:
            return b"$-1\r\n"

        value = str(value)

        return (
            f"${len(value)}{RESP.CRLF}"
            f"{value}"
            f"{RESP.CRLF}"
        ).encode()

    @staticmethod
    def array(values) -> bytes:

        response = f"*{len(values)}{RESP.CRLF}"

        for item in values:

            response += RESP.encode(item).decode()

        return response.encode()

    # ---------------------------------------------------
    # Automatic Encoder
    # ---------------------------------------------------

    @staticmethod
    def encode(value: Any) -> bytes:

        if value is None:
            return RESP.bulk_string(None)

        if isinstance(value, bool):
            return RESP.integer(int(value))

        if isinstance(value, int):
            return RESP.integer(value)

        if isinstance(value, list):
            return RESP.array(value)

        if isinstance(value, tuple):
            return RESP.array(list(value))

        if isinstance(value, str):

            if value == "OK":
                return RESP.simple_string("OK")

            if value.startswith("ERR"):
                return RESP.error(value)

            if value == "(nil)":
                return RESP.bulk_string(None)

            return RESP.bulk_string(value)

        return RESP.bulk_string(str(value))

    # ---------------------------------------------------
    # Build RESP Array
    # ---------------------------------------------------

    @staticmethod
    def build_command(command: str, *args):

        values = [command.upper()]

        values.extend(map(str, args))

        return RESP.array(values)