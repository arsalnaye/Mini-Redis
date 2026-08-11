# Mini Redis

A lightweight Redis-inspired in-memory key-value database built from scratch in Python.

Mini Redis demonstrates the core concepts behind a Redis-style database, including in-memory storage, key expiration, persistence, client-server networking, protocol serialization, concurrency, and automated testing.

## Features

- In-memory key-value storage
- `SET`, `GET`, `DEL`
- `EXISTS`, `KEYS`, `DBSIZE`
- `MSET`, `MGET`
- `INCR`, `DECR`
- `EXPIRE`, `TTL`, `PERSIST`
- `TYPE`
- `FLUSHALL`
- `PING`, `ECHO`
- `INFO`, `SAVE`, `HELP`
- Append-Only File (AOF) persistence
- Data recovery after server restart
- RESP-inspired serialization
- TCP client-server communication
- Multithreaded client handling
- Thread-safe database operations
- Structured server logging
- 82 automated pytest tests

---

## Architecture

```text
                    +----------------+
                    |  Mini Redis    |
                    |     Client     |
                    +-------+--------+
                            |
                            | TCP
                            |
                    +-------v--------+
                    |  TCP Server    |
                    +-------+--------+
                            |
                    +-------v--------+
                    | RESP Protocol  |
                    |   + Parser     |
                    +-------+--------+
                            |
                    +-------v--------+
                    |    Command     |
                    |   Dispatcher   |
                    +-------+--------+
                            |
                    +-------v--------+
                    |    Command     |
                    |    Handlers    |
                    +-------+--------+
                            |
                    +-------v--------+
                    | Thread-Safe    |
                    |   Database     |
                    +-------+--------+
                       |          |
                       |          |
                +------v---+  +---v------+
                |   TTL    |  |   AOF    |
                | Expiry   |  |Persistence|
                +----------+  +----------+