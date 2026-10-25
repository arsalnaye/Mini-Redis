"""Mini Redis web demo: a small HTTP adapter around the existing command engine."""
from __future__ import annotations

import shlex
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from commands import CommandDispatcher
from database import MiniRedisDB

BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="Mini Redis Web Demo",
    description="Browser interface for the Mini Redis command engine.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")

# The web demo owns one engine instance. The original TCP server remains
# available separately via `python server.py`.
db = MiniRedisDB()
dispatcher = CommandDispatcher(db)
_started_at = time.time()

try:
    dispatcher.replay()
except Exception as exc:
    # Keep the UI available if an old AOF is malformed.
    print(f"AOF replay warning: {exc}")


class CommandRequest(BaseModel):
    command: str = Field(min_length=1, max_length=2000)


def _safe_result(value: Any) -> Any:
    """Convert command results into JSON-compatible values."""
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value

    if isinstance(value, (list, tuple)):
        return [_safe_result(item) for item in value]

    if isinstance(value, dict):
        return {str(key): _safe_result(item) for key, item in value.items()}

    return str(value)


@app.get("/")
def index():
    """Serve the Mini Redis web interface."""
    return FileResponse(WEB_DIR / "index.html")


@app.get("/api/health")
def health():
    """Health check for deployment platforms."""
    return {
        "status": "ok",
        "name": "Mini Redis",
        "version": "1.0.0",
    }


@app.get("/api/state")
def state():
    """Return the current database state and supported public commands."""
    info = db.info()

    return {
        "status": "online",
        "keys": db.snapshot(),
        "dbsize": db.dbsize(),
        "uptime": int(time.time() - _started_at),
        "memory_estimate": info.get("memory", 0),
        "commands": [
            "SET",
            "GET",
            "DEL",
            "EXISTS",
            "KEYS",
            "MSET",
            "MGET",
            "INCR",
            "DECR",
            "EXPIRE",
            "TTL",
            "PERSIST",
            "TYPE",
            "DBSIZE",
            "PING",
            "ECHO",
            "INFO",
            "SAVE",
            "HELP",
        ],
    }


@app.post("/api/command")
def run_command(payload: CommandRequest):
    """Parse and execute a command, blocking destructive public operations."""
    try:
        parts = shlex.split(payload.command.strip())
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Could not parse command: {exc}",
        ) from exc

    if not parts:
        raise HTTPException(
            status_code=400,
            detail="Enter a command first.",
        )

    command, *args = parts
    command = command.upper()

    # Do not allow the public web interface to erase the entire database.
    if command == "FLUSHALL":
        raise HTTPException(
            status_code=403,
            detail="FLUSHALL is disabled in the public demo.",
        )

    started = time.perf_counter()

    result = dispatcher.execute(command, args)

    elapsed_ms = round((time.perf_counter() - started) * 1000, 3)
    result = _safe_result(result)
    is_error = isinstance(result, str) and result.startswith("ERR")

    return {
        "command": command,
        "result": result,
        "ok": not is_error,
        "elapsed_ms": elapsed_ms,
        "dbsize": db.dbsize(),
    }