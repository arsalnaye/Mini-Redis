"""
persistence.py

Append Only File (AOF) persistence layer.

Responsible for:
- Creating the data directory
- Creating the AOF file
- Writing commands safely
- Loading commands during startup
- Clearing persistence
"""

import os
import threading

from config import DATA_DIR, AOF_FILE


class AOFPersistence:

    def __init__(self):

        self.lock = threading.Lock()

        self._initialize()

    # -------------------------------------------------
    # Initialization
    # -------------------------------------------------

    def _initialize(self):

        os.makedirs(DATA_DIR, exist_ok=True)

        if not os.path.exists(AOF_FILE):

            with open(AOF_FILE, "w", encoding="utf-8"):
                pass

    # -------------------------------------------------
    # Append Command
    # -------------------------------------------------

    def append(self, command: str):

        command = command.strip()

        if not command:
            return

        with self.lock:

            with open(AOF_FILE, "a", encoding="utf-8") as file:

                file.write(command)

                file.write("\n")

                file.flush()

    # -------------------------------------------------
    # Load Commands
    # -------------------------------------------------

    def load(self):

        self._initialize()

        commands = []

        with self.lock:

            with open(AOF_FILE, "r", encoding="utf-8") as file:

                for line in file:

                    line = line.strip()

                    if line:

                        commands.append(line)

        return commands

    # -------------------------------------------------
    # Clear AOF
    # -------------------------------------------------

    def clear(self):

        with self.lock:

            with open(AOF_FILE, "w", encoding="utf-8"):
                pass

    # -------------------------------------------------
    # File Size
    # -------------------------------------------------

    def size(self):

        self._initialize()

        return os.path.getsize(AOF_FILE)

    # -------------------------------------------------
    # Exists
    # -------------------------------------------------

    def exists(self):

        return os.path.exists(AOF_FILE)

    # -------------------------------------------------
    # Read Raw File
    # -------------------------------------------------

    def read_raw(self):

        self._initialize()

        with self.lock:

            with open(AOF_FILE, "r", encoding="utf-8") as file:

                return file.read()

    # -------------------------------------------------
    # Rewrite (Future Feature)
    # -------------------------------------------------

    def rewrite(self, commands):

        """
        Completely rewrites the AOF.

        Useful later for AOF compaction.
        """

        with self.lock:

            with open(AOF_FILE, "w", encoding="utf-8") as file:

                for command in commands:

                    file.write(command.strip())

                    file.write("\n")