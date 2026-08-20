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
## Live deployment (Railway)

This project can expose both interfaces from one Railway service:

- **Browser/API:** Railway HTTPS domain → the Flask web demo
- **TCP:** Railway TCP Proxy → Mini-Redis on internal port `6379`

Railway supports HTTP and TCP exposure on the same service. Create a TCP Proxy targeting
the internal `6379` port, then generate the normal HTTPS domain for the service.

### Environment variables

```text
MINI_REDIS_HOST=0.0.0.0
MINI_REDIS_TCP_PORT=6379
MINI_REDIS_DATA_DIR=/data
```

Railway provides `PORT` automatically for the HTTP service.

### Railway volume

For persistence across deployments/restarts, attach a Railway Volume and mount it at:

```text
/data
```

### TCP client

After Railway gives you a TCP proxy such as:

```text
example.proxy.rlwy.net:12345
```

run the client with those host/port values, or set:

```text
MINI_REDIS_HOST=example.proxy.rlwy.net
MINI_REDIS_TCP_PORT=12345
```

### Security note

This demo has no authentication or TLS at the Mini-Redis protocol layer. Do not expose
sensitive data or use it as a production Redis replacement without adding authentication,
encryption, rate limiting, and other hardening.
