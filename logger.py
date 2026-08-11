"""
logger.py

Logging system for Mini Redis.
"""

import logging
import os
import threading

from config import DATA_DIR, LOG_FILE, LOG_LEVEL

# ---------------------------------------------------------
# Create data directory
# ---------------------------------------------------------

os.makedirs(DATA_DIR, exist_ok=True)

# ---------------------------------------------------------
# Logger
# ---------------------------------------------------------

logger = logging.getLogger("MiniRedis")

logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

logger.propagate = False

_formatter = logging.Formatter(
    "%(asctime)s | %(levelname)-8s | %(message)s",
    "%Y-%m-%d %H:%M:%S"
)

# ---------------------------------------------------------
# File Handler
# ---------------------------------------------------------

file_handler = logging.FileHandler(
    LOG_FILE,
    encoding="utf-8"
)

file_handler.setFormatter(_formatter)

# ---------------------------------------------------------
# Console Handler
# ---------------------------------------------------------

console_handler = logging.StreamHandler()

console_handler.setFormatter(_formatter)

# ---------------------------------------------------------
# Avoid duplicate handlers
# ---------------------------------------------------------

if not logger.handlers:

    logger.addHandler(file_handler)

    logger.addHandler(console_handler)

# ---------------------------------------------------------
# Thread Lock
# ---------------------------------------------------------

_lock = threading.Lock()

# ---------------------------------------------------------
# Logging Functions
# ---------------------------------------------------------


def info(message: str):

    with _lock:
        logger.info(message)


def warning(message: str):

    with _lock:
        logger.warning(message)


def error(message: str):

    with _lock:
        logger.error(message)


def debug(message: str):

    with _lock:
        logger.debug(message)


def critical(message: str):

    with _lock:
        logger.critical(message)


# ---------------------------------------------------------
# Server Logs
# ---------------------------------------------------------


def server_started(host: str, port: int):

    info(f"Server started on {host}:{port}")


def server_stopped():

    info("Server stopped")


# ---------------------------------------------------------
# Client Logs
# ---------------------------------------------------------


def client_connected(address):

    info(f"Client connected : {address}")


def client_disconnected(address):

    info(f"Client disconnected : {address}")


# ---------------------------------------------------------
# Command Logs
# ---------------------------------------------------------


def command(command_name: str, address=None):

    if address is None:

        info(f"Command : {command_name}")

    else:

        info(f"{address} -> {command_name}")


# ---------------------------------------------------------
# Persistence Logs
# ---------------------------------------------------------


def persistence(message: str):

    info(f"AOF : {message}")


# ---------------------------------------------------------
# Exception Logs
# ---------------------------------------------------------


def exception(exc):

    logger.exception(exc)