"""
commands.py

Command Dispatcher

Receives:

    command = "SET"
    args = ["name", "Alice"]

and dispatches it to the correct handler.
"""

from handlers import CommandHandler
from persistence import AOFPersistence
from config import SUPPORTED_COMMANDS


class CommandDispatcher:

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

    def __init__(self, database):

        self.database = database

        self.handler = CommandHandler(database)

        self.persistence = AOFPersistence()

        self.commands = {

            "SET": self.handler.set,
            "GET": self.handler.get,
            "DEL": self.handler.delete,

            "EXISTS": self.handler.exists,
            "KEYS": self.handler.keys,
            "TYPE": self.handler.type,
            "DBSIZE": self.handler.dbsize,
            "FLUSHALL": self.handler.flushall,

            "MSET": self.handler.mset,
            "MGET": self.handler.mget,

            "INCR": self.handler.incr,
            "DECR": self.handler.decr,

            "TTL": self.handler.ttl,
            "EXPIRE": self.handler.expire,
            "PERSIST": self.handler.persist,

            "PING": self.handler.ping,
            "ECHO": self.handler.echo,
            "INFO": self.handler.info,
            "SAVE": self.handler.save,
            "HELP": self.handler.help,
        }

    # ------------------------------------------------------

    def execute(
        self,
        command: str,
        args=None,
        replay=False
    ):

        if args is None:
            args = []

        command = command.upper()

        if command not in SUPPORTED_COMMANDS:

            return f"ERR unknown command '{command}'"

        if command not in self.commands:

            return f"ERR command '{command}' not implemented"

        try:

            result = self.commands[command](args)

            if (
                not replay
                and command in self.WRITE_COMMANDS
                and not (
                    isinstance(result, str)
                    and result.startswith("ERR")
                )
            ):

                line = " ".join(
                    [command] + list(map(str, args))
                )

                self.persistence.append(line)

            return result

        except Exception as e:

            return f"ERR {e}"

    # ------------------------------------------------------

    def replay(self):

        commands = self.persistence.load()

        for line in commands:

            parts = line.split()

            if not parts:
                continue

            command = parts[0]

            args = parts[1:]

            self.execute(
                command,
                args,
                replay=True,
            )