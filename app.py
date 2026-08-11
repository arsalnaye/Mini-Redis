from database import MiniRedisDB
from commands import CommandDispatcher

db = MiniRedisDB()
dispatcher = CommandDispatcher(db)

print("=" * 50)
print(" Mini Redis ")
print(" Type EXIT to quit")
print("=" * 50)

while True:

    command_line = input("redis> ").strip()

    if not command_line:
        continue

    if command_line.upper() == "EXIT":
        print("Goodbye!")
        break

    parts = command_line.split()

    command = parts[0]

    args = parts[1:]

    result = dispatcher.execute(command, args)

    print(result)