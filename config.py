"""
config.py

Global configuration for Mini Redis.
"""

from pathlib import Path

# ==========================================================
# Project Paths
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
LOG_DIR = DATA_DIR / "logs"

DATA_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

# ==========================================================
# Persistence
# ==========================================================

AOF_FILE = DATA_DIR / "appendonly.aof"

SNAPSHOT_FILE = DATA_DIR / "dump.json"

LOG_FILE = LOG_DIR / "server.log"

# ==========================================================
# Network
# ==========================================================

HOST = "127.0.0.1"

PORT = 6379

BUFFER_SIZE = 4096

MAX_CONNECTIONS = 25

SOCKET_TIMEOUT = 60

# ==========================================================
# Background Tasks
# ==========================================================

TTL_CLEANUP_INTERVAL = 1

AUTO_SAVE_INTERVAL = 60

# ==========================================================
# Server
# ==========================================================

SERVER_NAME = "MiniRedis"

VERSION = "1.0.0"

ENCODING = "utf-8"

CRLF = "\r\n"

# ==========================================================
# Logging
# ==========================================================

LOG_LEVEL = "INFO"

# ==========================================================
# Supported Commands
# ==========================================================

SUPPORTED_COMMANDS = {
    # String
    "SET",
    "GET",
    "DEL",

    # Multiple Keys
    "MSET",
    "MGET",

    # Numbers
    "INCR",
    "DECR",

    # Expiration
    "EXPIRE",
    "TTL",
    "PERSIST",

    # Database
    "KEYS",
    "EXISTS",
    "TYPE",
    "DBSIZE",
    "FLUSHALL",

    # Utility
    "PING",
    "ECHO",
    "INFO",
    "SAVE",
    "HELP",
}

# ==========================================================
# Write Commands
# ==========================================================

WRITE_COMMANDS = {
    "SET",
    "DEL",
    "MSET",
    "INCR",
    "DECR",
    "FLUSHALL",
    "EXPIRE",
    "PERSIST",
}