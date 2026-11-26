"""Local same-origin server for the simulator pages.

CircuitJS's JavaScript interface only works when the page controlling it and
CircuitJS itself share an origin. So this server does two things:

* serves the pages in `assets/` (module_a.html, gate_sim.html, ...) at `/<file>`
* proxies the public CircuitJS web app from falstad.com at `/circuit/...`

It also holds the logic-gate state that Streamlit publishes and the gate
simulator page polls (`/api/gate_state`), so toggling an input updates the
circuit without reloading the iframe.
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ASSETS = Path(__file__).resolve().parents[1] / "assets"
HOST = "127.0.0.1"
PORT = 8765
BASE_URL = f"http://{HOST}:{PORT}"
REMOTE_BASE = "https://www.falstad.com"

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
}

_server = None
_lock = threading.Lock()
_gate_state = {"gate": "NOT", "a": 0, "b": 0}


def set_gate_state(gate: str, a: int, b: int) -> None:
    """Publish the selected gate and its inputs for the Module B simulator page."""
    _gate_state.update(gate=str(gate), a=int(bool(a)), b=int(bool(b)))


class _Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        pass  # keep the Streamlit terminal readable while CircuitJS loads many assets

    def _send(self, body: bytes, content_type: str, cache: str = "no-store", status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # noqa: N802
        path, _, query = self.path.partition("?")

        if path == "/api/gate_state":
            self._send(json.dumps(_gate_state).encode(), "application/json")
        elif path.startswith("/circuit/"):
            self._proxy_circuitjs(path, query)
        else:
            self._serve_asset(path.lstrip("/"))

    def _serve_asset(self, name: str):
        """Serve a plain .html/.js/.css file from assets/ (no subfolders)."""
        file = ASSETS / name
        content_type = CONTENT_TYPES.get(file.suffix)
        if "/" in name or content_type is None or not file.is_file():
            self.send_error(404, "Not found")
            return
        self._send(file.read_bytes(), content_type)

    def _proxy_circuitjs(self, path: str, query: str):
        """Fetch a CircuitJS asset from falstad.com. Only /circuit/... is proxied."""
        url = REMOTE_BASE + path + ("?" + query if query else "")
        request = Request(url, headers={
            "User-Agent": "Mozilla/5.0 (compatible; TransistorToQubit/1.0)",
            "Accept-Encoding": "identity",
        })
        try:
            with urlopen(request, timeout=25) as response:
                body = response.read()
                content_type = response.headers.get("Content-Type", "application/octet-stream")
                status = response.status
        except HTTPError as exc:
            self.send_error(exc.code, f"CircuitJS returned HTTP {exc.code}")
        except (URLError, TimeoutError, OSError) as exc:
            self.send_error(502, f"Could not fetch CircuitJS asset: {exc}")
        else:
            self._send(body, content_type, cache="no-cache", status=status)


def start_circuitjs_proxy() -> str:
    """Start the server once (idempotent) and return its base URL."""
    global _server
    with _lock:
        if _server is None:
            _server = ThreadingHTTPServer((HOST, PORT), _Handler)
            _server.daemon_threads = True
            threading.Thread(target=_server.serve_forever, daemon=True).start()
    return BASE_URL
