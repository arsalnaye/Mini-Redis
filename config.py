"""
config.py

Global configuration for Mini Redis.
"""

from pathlib import Path
import os

# ==========================================================
# Project Paths
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

# Railway volumes can be mounted at /data. Locally, keep data beside the project.
DATA_DIR = Path(os.getenv("MINI_REDIS_DATA_DIR", str(BASE_DIR / "data")))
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

HOST = os.getenv("MINI_REDIS_HOST", "0.0.0.0")

# Raw TCP port used by the Mini-Redis protocol. Railway TCP Proxy should target this port.
PORT = int(os.getenv("MINI_REDIS_TCP_PORT", "6379"))

# HTTP port is provided by Railway for the browser/API service.
HTTP_PORT = int(os.getenv("PORT", "8000"))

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