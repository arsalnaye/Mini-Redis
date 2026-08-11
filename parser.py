"""
parser.py

Mini Redis Command Parser

Supports:
1. Plain text commands
   Example:
       SET name Alice

2. RESP Arrays
   Example:

       *3
       $3
       SET
       $4
       name
       $5
       Alice

Returns

    ("SET", ["name", "Alice"])
"""

from typing import List, Tuple


class CommandParser:

    @staticmethod
    def parse(data: bytes) -> Tuple[str, List[str]]:
        """
        Detect packet type automatically.
        """

        if not data:
            raise ValueError("Empty request")

        if data.startswith(b"*"):
            return CommandParser.parse_resp(data)

        return CommandParser.parse_plain(data)

    # ---------------------------------------------------------

    @staticmethod
    def parse_plain(data: bytes):

        text = data.decode("utf-8").strip()

        if not text:
            raise ValueError("Empty command")

        parts = text.split()

        command = parts[0].upper()

        args = parts[1:]

        return command, args

    # ---------------------------------------------------------

    @staticmethod
    def parse_resp(data: bytes):

        text = data.decode("utf-8")

        lines = text.split("\r\n")

        if not lines:
            raise ValueError("Invalid RESP")

        if not lines[0].startswith("*"):
            raise ValueError("Invalid RESP array")

        try:
            expected = int(lines[0][1:])
        except Exception:
            raise ValueError("Invalid RESP array length")

        values = []

        index = 1

        while index < len(lines):

            line = lines[index]

            if line.startswith("$"):

                index += 1

                if index >= len(lines):
                    break

                values.append(lines[index])

            index += 1

        if len(values) != expected:
            raise ValueError("Malformed RESP packet")

        command = values[0].upper()

        args = values[1:]

        return command, args

    # ---------------------------------------------------------

    @staticmethod
    def tokenize(command: str):

        command = command.strip()

        if not command:
            return []

        return command.split()

    # ---------------------------------------------------------

    @staticmethod
    def build_plain(command: str, *args):

        command = command.upper()

        if args:

            return command + " " + " ".join(map(str, args))

        return command