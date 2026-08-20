"""
web.py - dependency-free HTTP demo/API for Mini Redis.
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json

_server = None
_http_server = None


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mini Redis</title>
<style>
body{font-family:system-ui,-apple-system,Segoe UI,sans-serif;max-width:900px;margin:40px auto;padding:0 20px;line-height:1.5}
.card{border:1px solid #ddd;border-radius:14px;padding:20px;margin:16px 0}
input,button{font:inherit;padding:10px;border-radius:8px;border:1px solid #bbb}
input{width:70%} button{cursor:pointer}
pre{background:#f5f5f5;padding:14px;border-radius:10px;white-space:pre-wrap}
code{background:#f2f2f2;padding:2px 5px;border-radius:5px}
small{color:#666}
</style>
</head>
<body>
<h1>Mini Redis</h1>
<p>A Redis-inspired key-value database written in Python.</p>
<div class="card">
<h2>Browser console</h2>
<p>Try: <code>SET name Arslan</code>, <code>GET name</code>, <code>INCR counter</code>, <code>KEYS</code>, <code>INFO</code></p>
<input id="cmd" placeholder="GET name" onkeydown="if(event.key==='Enter')run()">
<button onclick="run()">Run</button>
<pre id="out">Ready.</pre>
</div>
<div class="card">
<h2>API</h2>
<p><code>POST /api/command</code> with JSON <code>{"command":"GET name"}</code></p>
<p><code>GET /health</code> for deployment health checks.</p>
</div>
<script>
async function run(){
  const command=document.getElementById('cmd').value.trim();
  if(!command)return;
  const r=await fetch('/api/command',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({command})});
  const data=await r.json();
  document.getElementById('out').textContent=JSON.stringify(data.result ?? data.error,null,2);
}
</script>
</body>
</html>"""


def configure(server):
    global _server
    _server = server


def start_http(host, port):
    global _http_server
    if _http_server is not None:
        return
    _http_server = ThreadingHTTPServer((host, port), MiniRedisHTTPHandler)
    _http_server.daemon_threads = True
    _http_server.serve_forever()


class MiniRedisHTTPHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print("[HTTP] " + (fmt % args))

    def send_json(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            data = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        if self.path == "/health":
            self.send_json(200, {"status": "ok", "service": "mini-redis"})
            return

        if self.path == "/api/info":
            if _server is None:
                self.send_json(503, {"error": "server not initialized"})
                return
            self.send_json(200, {"result": _server.dispatcher.execute("INFO", [])})
            return

        self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/command":
            self.send_json(404, {"error": "not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
            command_line = str(payload.get("command", "")).strip()

            if not command_line:
                self.send_json(400, {"error": "command is required"})
                return

            if _server is None:
                self.send_json(503, {"error": "server not initialized"})
                return

            parts = command_line.split()
            result = _server.dispatcher.execute(parts[0], parts[1:])
            self.send_json(200, {"command": command_line, "result": result})
        except Exception as exc:
            self.send_json(400, {"error": str(exc)})
