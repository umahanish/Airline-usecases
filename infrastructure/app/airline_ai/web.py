"""A very small JSON web server and client on the standard library, shared by every service.

The services stay readable for a class: one file each, no web framework to learn. In production you
would put them behind a framework and an API gateway; the routes and payloads stay the same.
"""

from __future__ import annotations

import json
import logging
import re
import sys
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable

Handler = Callable[[dict[str, Any], dict[str, str]], tuple[int, Any]]

MAX_BODY_BYTES = 1_000_000  # refuse bigger request bodies: nothing here needs more


def log(event: str, **fields: Any) -> None:
    """One JSON line per event on stdout. Never log raw prompts, names or booking references."""
    print(json.dumps({"ts": round(time.time(), 3), "event": event, **fields}, default=str), flush=True)


class Router:
    def __init__(self) -> None:
        self.routes: list[tuple[str, re.Pattern[str], Handler]] = []

    def add(self, method: str, pattern: str, handler: Handler) -> None:
        # "/flights/{flight_id}" becomes a regex with a named group.
        regex = "^" + re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", pattern) + "$"
        self.routes.append((method, re.compile(regex), handler))

    def get(self, pattern: str) -> Callable[[Handler], Handler]:
        def wrap(fn: Handler) -> Handler:
            self.add("GET", pattern, fn)
            return fn
        return wrap

    def post(self, pattern: str) -> Callable[[Handler], Handler]:
        def wrap(fn: Handler) -> Handler:
            self.add("POST", pattern, fn)
            return fn
        return wrap

    def dispatch(self, method: str, path: str, body: dict[str, Any]) -> tuple[int, Any]:
        path = path.split("?", 1)[0]
        for m, regex, handler in self.routes:
            match = regex.match(path)
            if m == method and match:
                return handler(body, match.groupdict())
        return 404, {"error": f"no route for {method} {path}"}


def serve(router: Router, port: int, name: str) -> None:
    class RequestHandler(BaseHTTPRequestHandler):
        server_version = name

        def _send(self, status: int, payload: Any) -> None:
            data = json.dumps(payload, default=str).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _handle(self, method: str) -> None:
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BODY_BYTES:
                self._send(413, {"error": "request body too large"})
                return
            raw = self.rfile.read(length) if length else b""
            try:
                body = json.loads(raw) if raw else {}
                if not isinstance(body, dict):
                    raise ValueError("body must be a JSON object")
            except ValueError as exc:
                self._send(400, {"error": f"bad JSON: {exc}"})
                return
            try:
                status, payload = router.dispatch(method, self.path, body)
            except (KeyError, ValueError, TypeError) as exc:
                status, payload = 400, {"error": f"{type(exc).__name__}: {exc}"}
            except Exception as exc:  # noqa: BLE001 - a service must answer, not crash
                log("error", service=name, path=self.path.split("?", 1)[0], error=type(exc).__name__)
                status, payload = 500, {"error": "internal error"}
            self._send(status, payload)

        def do_GET(self) -> None:  # noqa: N802 - the stdlib names it so
            self._handle("GET")

        def do_POST(self) -> None:  # noqa: N802
            self._handle("POST")

        def log_message(self, fmt: str, *args: Any) -> None:  # quiet: we log JSON ourselves
            return

    httpd = ThreadingHTTPServer(("0.0.0.0", port), RequestHandler)  # NOSONAR - containers listen on all interfaces
    log("listening", service=name, port=port)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        sys.exit(0)


def call(method: str, url: str, body: dict[str, Any] | None = None, timeout: float = 10.0) -> Any:
    """Call another service. Raises RuntimeError with the status and message on failure."""
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - internal service names only
            return json.loads(resp.read() or b"null")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:300]
        raise RuntimeError(f"HTTP {exc.code} from {url}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f"cannot reach {url}: {exc}") from exc


def quiet_logging() -> None:
    logging.basicConfig(level=logging.WARNING)
