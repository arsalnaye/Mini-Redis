"""
server.py

Mini Redis TCP Server

Features
--------
- TCP socket server
- Multiple simultaneous clients
- Plain-text command support
- RESP command support
- RESP responses
- Thread-per-client architecture
- Background TTL cleanup
- AOF replay on startup
- Graceful shutdown
- Client connection logging
"""

import socket
import threading
import time
import os

from config import (
    HOST,
    PORT,
    BUFFER_SIZE,
    MAX_CONNECTIONS,
    TTL_CLEANUP_INTERVAL,
    HTTP_PORT,
)

from database import MiniRedisDB
from commands import CommandDispatcher
from parser import CommandParser
from protocol import RESP

import logger
from web import configure as configure_web, start_http


# ==========================================================
# Client Session
# ==========================================================


class ClientSession:
    """
    Represents one connected TCP client.
    """

    def __init__(self, socket_, address):

        self.socket = socket_
        self.address = address

        self.connected = True

        self.lock = threading.Lock()

    # ------------------------------------------------------

    def send(self, data):
        """
        Send data to the client.

        If data is already bytes, send it directly.
        Otherwise encode it using RESP.
        """

        if not self.connected:
            return

        try:

            if isinstance(data, bytes):

                payload = data

            else:

                payload = RESP.encode(data)

            with self.lock:

                self.socket.sendall(payload)

        except (BrokenPipeError, ConnectionResetError):

            self.connected = False

    # ------------------------------------------------------

    def receive(self):
        """
        Receive data from the client.
        """

        if not self.connected:
            return b""

        return self.socket.recv(BUFFER_SIZE)

    # ------------------------------------------------------

    def close(self):
        """
        Safely close the client connection.
        """

        if not self.connected:
            return

        self.connected = False

        try:

            self.socket.shutdown(
                socket.SHUT_RDWR
            )

        except OSError:
            pass

        try:

            self.socket.close()

        except OSError:
            pass


# ==========================================================
# Mini Redis Server
# ==========================================================


class MiniRedisServer:

    """
    Main Mini Redis TCP server.
    """

    def __init__(self):

        self.running = False

        # --------------------------------------------------
        # Database
        # --------------------------------------------------

        self.database = MiniRedisDB()

        # --------------------------------------------------
        # Command Dispatcher
        # --------------------------------------------------

        self.dispatcher = CommandDispatcher(
            self.database
        )

        # --------------------------------------------------
        # Recover persisted commands
        # --------------------------------------------------

        try:

            self.dispatcher.replay()

            logger.info(
                "AOF replay completed successfully"
            )

        except Exception as e:

            logger.error(
                f"AOF replay failed: {e}"
            )

        # --------------------------------------------------
        # Server Socket
        # --------------------------------------------------

        self.server = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM,
        )

        self.server.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1,
        )

        # --------------------------------------------------
        # Client Management
        # --------------------------------------------------

        self.clients = []

        self.clients_lock = threading.Lock()

        # --------------------------------------------------
        # Server Lock
        # --------------------------------------------------

        self.lock = threading.Lock()

        # --------------------------------------------------
        # Threads
        # --------------------------------------------------

        self.cleanup_thread = None

    # ======================================================
    # START SERVER
    # ======================================================

    def start(self):

        if self.running:
            return

        try:

            self.server.bind(
                (HOST, PORT)
            )

            self.server.listen(
                MAX_CONNECTIONS
            )

        except OSError as e:

            logger.error(
                f"Could not start server: {e}"
            )

            self.server.close()

            raise

        self.running = True

        # --------------------------------------------------
        # Start HTTP demo/API
        # --------------------------------------------------

        self.start_http()

        # --------------------------------------------------
        # Start TTL cleanup thread
        # --------------------------------------------------

        self.cleanup_thread = threading.Thread(
            target=self.cleanup_worker,
            name="TTL-Cleanup",
            daemon=True,
        )

        self.cleanup_thread.start()

        # --------------------------------------------------
        # Logging
        # --------------------------------------------------

        logger.server_started(
            HOST,
            PORT
        )

        print("=" * 60)
        print(" Mini Redis Server ")
        print("=" * 60)
        print(
            f"Listening on {HOST}:{PORT}"
        )
        print(
            "Supports multiple TCP clients"
        )
        print(
            "Press Ctrl+C to stop"
        )
        print("=" * 60)

        # --------------------------------------------------
        # Accept clients
        # --------------------------------------------------

        try:

            while self.running:

                try:

                    client_socket, address = (
                        self.server.accept()
                    )

                except OSError:

                    # Socket was closed during shutdown
                    if not self.running:
                        break

                    raise

                client = ClientSession(
                    client_socket,
                    address,
                )

                self.add_client(client)

                thread = threading.Thread(
                    target=self.handle_client,
                    args=(client,),
                    name=f"Client-{address}",
                    daemon=True,
                )

                thread.start()

        except KeyboardInterrupt:

            print(
                "\nShutdown requested..."
            )

        except Exception as e:

            logger.exception(e)

        finally:

            self.shutdown()

    # ======================================================
    # HANDLE CLIENT
    # ======================================================

    def handle_client(self, client):
        """
        Handle one connected client.

        Every client gets its own thread.
        """

        address = client.address

        logger.client_connected(
            address
        )

        try:

            # --------------------------------------------------
            # Welcome message
            # --------------------------------------------------

            client.send(
                "MiniRedis Ready"
            )

            # --------------------------------------------------
            # Command Loop
            # --------------------------------------------------

            while (
                self.running
                and client.connected
            ):

                try:

                    packet = client.receive()

                except (
                    ConnectionResetError,
                    ConnectionAbortedError,
                ):

                    break

                except OSError:

                    break

                # --------------------------------------------------
                # Client disconnected
                # --------------------------------------------------

                if not packet:

                    break

                # --------------------------------------------------
                # Parse command
                # --------------------------------------------------

                try:

                    command, args = (
                        CommandParser.parse(packet)
                    )

                except UnicodeDecodeError:

                    client.send(
                        "ERR invalid UTF-8 data"
                    )

                    continue

                except ValueError as e:

                    client.send(
                        f"ERR {e}"
                    )

                    continue

                # --------------------------------------------------
                # Log command
                # --------------------------------------------------

                logger.command(
                    command,
                    address,
                )

                # --------------------------------------------------
                # EXIT
                # --------------------------------------------------

                if command == "EXIT":

                    client.send(
                        "Goodbye"
                    )

                    break

                # --------------------------------------------------
                # Execute command
                # --------------------------------------------------

                response = (
                    self.dispatcher.execute(
                        command,
                        args,
                    )
                )

                # --------------------------------------------------
                # Send response
                # --------------------------------------------------

                client.send(
                    response
                )

        except Exception as e:

            logger.exception(e)

            try:

                client.send(
                    "ERR internal server error"
                )

            except Exception:

                pass

        finally:

            client.close()

            self.remove_client(
                client
            )

            logger.client_disconnected(
                address
            )

    # ======================================================
    # ADD CLIENT
    # ======================================================

    def add_client(self, client):

        with self.clients_lock:

            self.clients.append(
                client
            )

    # ======================================================
    # REMOVE CLIENT
    # ======================================================

    def remove_client(self, client):

        with self.clients_lock:

            if client in self.clients:

                self.clients.remove(
                    client
                )

    # ======================================================
    # TTL CLEANUP
    # ======================================================

    def cleanup_worker(self):
        """
        Background thread responsible for
        removing expired keys.
        """

        logger.info(
            "TTL cleanup thread started"
        )

        while self.running:

            try:

                self.database.cleanup_expired_keys()

            except Exception as e:

                logger.error(
                    f"TTL cleanup error: {e}"
                )

            # --------------------------------------------------
            # Wait before next cleanup
            # --------------------------------------------------

            for _ in range(
                TTL_CLEANUP_INTERVAL * 10
            ):

                if not self.running:
                    break

                time.sleep(0.1)

        logger.info(
            "TTL cleanup thread stopped"
        )

    # ======================================================
    # SHUTDOWN
    # ======================================================

    def shutdown(self):
        """
        Gracefully shut down the server.
        """

        with self.lock:

            if not self.running:

                # Still make sure socket is closed
                try:
                    self.server.close()
                except OSError:
                    pass

                return

            self.running = False

        print(
            "Stopping Mini Redis..."
        )

        logger.info(
            "Server shutdown initiated"
        )

        # --------------------------------------------------
        # Close listening socket
        # --------------------------------------------------

        try:

            self.server.shutdown(
                socket.SHUT_RDWR
            )

        except OSError:

            pass

        try:

            self.server.close()

        except OSError:

            pass

        # --------------------------------------------------
        # Close all clients
        # --------------------------------------------------

        with self.clients_lock:

            clients = list(
                self.clients
            )

        for client in clients:

            try:

                client.close()

            except Exception:

                pass

        # --------------------------------------------------
        # Clear client list
        # --------------------------------------------------

        with self.clients_lock:

            self.clients.clear()

        logger.server_stopped()

        print(
            "Mini Redis stopped."
        )

    # ======================================================
    # SERVER STATUS
    # ======================================================

    def is_running(self):

        return self.running

    # ======================================================
    # CLIENT COUNT
    # ======================================================

    def client_count(self):

        with self.clients_lock:

            return len(
                self.clients
            )

    # ======================================================
    # HTTP DEMO
    # ======================================================

    def start_http(self):
        """Start the browser/API service on Railway's HTTP port."""
        configure_web(self)
        thread = threading.Thread(
            target=lambda: web_app.run(
                host="0.0.0.0",
                port=HTTP_PORT,
                debug=False,
                use_reloader=False,
            ),
            name="HTTP-Demo",
            daemon=True,
        )
        thread.start()
        print(f"HTTP demo listening on 0.0.0.0:{HTTP_PORT}")



# ==========================================================
# MAIN
# ==========================================================


def main():

    server = MiniRedisServer()

    try:

        server.start()

    except KeyboardInterrupt:

        server.shutdown()

    except Exception as e:

        logger.exception(e)

        server.shutdown()


if __name__ == "__main__":

    main()