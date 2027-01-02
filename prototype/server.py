"""Local Phase 8A study. Start at repository root with python -m prototype.server."""

import json
import mimetypes
from contextlib import closing
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from prototype.sources import refresh
from recovery import Store
from recovery.__main__ import execute

from . import hevy

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
PRESS = json.loads((ROOT.parent / "docs/research/phase-03/press.json").read_text())
CHEST, DELT, TRICEPS = PRESS["links"]
MOVES = {
    PRESS["variant"]: (
        "30° incline press",
        "per_hand",
        "30deg-pronated-first-after-warmup-v1",
        PRESS["links"],
    ),
    "fly.pec.deck": (
        "Pec deck fly",
        "machine",
        "seated-fixed-elbow-v1",
        [
            dict(link, actions=["shoulder.horizontal_adduction"])
            for link in (CHEST, DELT)
        ],
    ),
    "pushdown.cable": (
        "Cable pushdown",
        "machine",
        "standing-bar-v1",
        [dict(TRICEPS, display="primary")],
    ),
}


def protocol(row):
    variant = row["move"]
    _, basis, version, _ = MOVES[variant]
    return {
        "variant": variant,
        "protocol": version,
        "basis": basis,
        "side": "both",
        "unit": "kg",
        "metric": "reps",
        "endpoint": "rir" if row["rir"] is not None else "unknown",
        "load": row["kg"],
        "target_rir": row["rir"],
    }


def forecast(data):
    now = datetime.now(UTC)
    scope = {"domain": "manual", "partition": "preview", "epoch": 0}
    revisions = []
    for i, row in enumerate(data["rows"]):
        if row["origin"] != "manual":
            raise ValueError("Independent manual sets only")
        at = row["at"]
        if datetime.fromisoformat(at) >= now:
            raise ValueError("Future record")
        status = {
            "target": "completed",
            "cap": "censored",
            "changed": "unverified",
            "stop": "interrupted",
        }[row["reason"]]
        key = f"s{i}"
        event = {
            "id": "1",
            "at": at,
            "kind": "work",
            "protocol": protocol(row),
            "value": row["reps"],
            "status": status,
        }
        session = {
            "id": key,
            "start": at,
            "end": at,
            "timing": "exact",
            "sets": [event],
        }
        revisions.append(
            {
                "schema": 1,
                "scope": scope,
                "id": key,
                "revision": 1,
                "available_at": now.isoformat(),
                "session": session,
            }
        )
    mapping = {"version": "study8a", "variants": {k: v[3] for k, v in MOVES.items()}}
    request = {
        "target": protocol(data),
        "times": [(now + timedelta(minutes=1)).isoformat()],
        "mapping": mapping,
        "tau_hours": 24,
    }
    with closing(Store()) as store:
        issue = execute(
            {
                "schema": 1,
                "scope": scope,
                "revisions": revisions,
                "as_of": now.isoformat(),
                "request": request,
            },
            store,
        )["issues"][0]
    return {
        "estimate": issue["estimate"],
        "n": issue["baseline"]["n"],
        "issued": issue["available_by"],
        "engine": issue["engine"],
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, body, mime="application/json"):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; frame-ancestors 'none'; object-src 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        host = f"127.0.0.1:{self.server.server_port}"
        return (
            self.headers.get("Host") == host
            and self.headers.get("Origin", f"http://{host}") == f"http://{host}"
        )

    def do_GET(self):
        if not self.allowed():
            return self.send_error(403)
        if self.path == "/moves":
            return self.respond(json.dumps(MOVES).encode())
        file = STATIC / ("gym.html" if self.path == "/" else self.path[1:])
        if file.parent != STATIC or not file.is_file() or file.is_symlink():
            return self.send_error(404)
        self.respond(
            file.read_bytes(),
            mimetypes.guess_type(file)[0] or "application/octet-stream",
        )

    def do_POST(self):
        if (
            not self.allowed()
            or (self.path != "/forecast" and not self.path.startswith("/hevy/"))
            or self.headers.get("Content-Type") != "application/json"
        ):
            return self.send_error(403)
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 250000:
                return self.send_error(413)
            data = json.loads(self.rfile.read(n))
            if self.path == "/forecast":
                result = forecast(data)
            else:
                # Needs an Origin, so that only this page can use the account.
                if not self.headers.get("Origin") or not isinstance(data, dict):
                    return self.send_error(403)
                result = hevy.answer(self.path, data)
        except hevy.Trouble as e:
            result = {"error": str(e), "code": e.code}
        except (KeyError, ValueError, TypeError, OverflowError):
            return self.send_error(400)
        self.respond(json.dumps(result).encode())


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8765), Handler) as server:
        print("http://127.0.0.1:8765", flush=True)
        Thread(target=refresh, daemon=True).start()
        server.serve_forever()
