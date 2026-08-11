"""
client.py

Mini Redis TCP Client.

Connects to the Mini Redis server,
sends commands, and decodes RESP responses.
"""

import socket

from config import (
    HOST,
    PORT,
    BUFFER_SIZE,
)


# ==========================================================
# RESP Response Decoder
# ==========================================================


class RESPClientDecoder:

    def __init__(self, data: bytes):

        self.data = data
        self.position = 0

    # ------------------------------------------------------

    def read_line(self):

        end = self.data.find(
            b"\r\n",
            self.position
        )

        if end == -1:
            raise ValueError(
                "Incomplete RESP response"
            )

        line = self.data[
            self.position:end
        ]

        self.position = end + 2

        return line.decode("utf-8")

    # ------------------------------------------------------

    def decode(self):

        if self.position >= len(self.data):

            return None

        prefix = chr(
            self.data[self.position]
        )

        self.position += 1

        # --------------------------------------------------
        # Simple String
        # --------------------------------------------------

        if prefix == "+":

            return self.read_line()

        # --------------------------------------------------
        # Error
        # --------------------------------------------------

        if prefix == "-":

            return f"ERR {self.read_line()}"

        # --------------------------------------------------
        # Integer
        # --------------------------------------------------

        if prefix == ":":

            return int(
                self.read_line()
            )

        # --------------------------------------------------
        # Bulk String
        # --------------------------------------------------

        if prefix == "$":

            length = int(
                self.read_line()
            )

            if length == -1:

                return None

            if (
                self.position + length
                > len(self.data)
            ):

                raise ValueError(
                    "Incomplete bulk string"
                )

            value = self.data[
                self.position:
                self.position + length
            ]

            self.position += length

            # Skip CRLF

            if self.data[
                self.position:
                self.position + 2
            ] != b"\r\n":

                raise ValueError(
                    "Invalid bulk string"
                )

            self.position += 2

            return value.decode("utf-8")

        # --------------------------------------------------
        # Array
        # --------------------------------------------------

        if prefix == "*":

            count = int(
                self.read_line()
            )

            if count == -1:

                return None

            result = []

            for _ in range(count):

                result.append(
                    self.decode()
                )

            return result

        raise ValueError(
            f"Unknown RESP type: {prefix}"
        )


# ==========================================================
# Decode Response
# ==========================================================


def decode_response(data: bytes):

    decoder = RESPClientDecoder(data)

    return decoder.decode()


# ==========================================================
# Client
# ==========================================================


class MiniRedisClient:

    def __init__(
        self,
        host=HOST,
        port=PORT,
    ):

        self.host = host
        self.port = port

        self.socket = None

    # ------------------------------------------------------

    def connect(self):

        self.socket = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        self.socket.connect(
            (
                self.host,
                self.port
            )
        )

        # Receive welcome message

        response = self.socket.recv(
            BUFFER_SIZE
        )

        try:

            result = decode_response(
                response
            )

            print(result)

        except Exception:

            print(
                response.decode(
                    "utf-8",
                    errors="replace"
                )
            )

    # ------------------------------------------------------

    def send_command(self, command):

        if not self.socket:

            raise RuntimeError(
                "Client is not connected"
            )

        # --------------------------------------------------
        # Send plain-text command
        # --------------------------------------------------

        self.socket.sendall(
            command.encode("utf-8")
        )

        # --------------------------------------------------
        # Receive response
        # --------------------------------------------------

        response = self.socket.recv(
            BUFFER_SIZE
        )

        return decode_response(
            response
        )

    # ------------------------------------------------------

    def close(self):

        if self.socket:

            try:

                self.socket.close()

            except OSError:

                pass

            self.socket = None


# ==========================================================
# Interactive CLI
# ==========================================================


def main():

    client = MiniRedisClient()

    try:

        client.connect()

        while True:

            try:

                command = input(
                    "redis> "
                ).strip()

            except EOFError:

                break

            if not command:

                continue

            if command.upper() == "EXIT":

                try:

                    response = (
                        client.send_command(
                            "EXIT"
                        )
                    )

                    print(response)

                except Exception:

                    pass

                break

            try:

                response = (
                    client.send_command(
                        command
                    )
                )

                print(response)

            except ConnectionResetError:

                print(
                    "Connection closed by server."
                )

                break

            except ConnectionAbortedError:

                print(
                    "Connection aborted."
                )

                break

            except BrokenPipeError:

                print(
                    "Connection lost."
                )

                break

            except Exception as e:

                print(
                    f"Error: {e}"
                )

    except ConnectionRefusedError:

        print(
            f"Could not connect to "
            f"{client.host}:{client.port}"
        )

        print(
            "Make sure the server is running."
        )

    finally:

        client.close()


# ==========================================================
# Entry Point
# ==========================================================


if __name__ == "__main__":

    main()