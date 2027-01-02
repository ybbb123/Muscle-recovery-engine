"""Read-only link to the owner's own Hevy account, for the local app.

The key stays in this process and in one private file outside the repository.
The browser can set or delete it but never read it back. Only the fields the
journal shows or uses are passed on: no photos, profile or visibility settings.
"""

import json
import os
import re
import ssl
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener

API = "https://api.hevyapp.com"
FILE = Path(
    os.environ.get("FORMA_HEVY_FILE") or Path.home() / ".config/forma/hevy.json"
)
WORKOUT = ("id", "title", "description", "start_time", "end_time", "updated_at")
EXERCISE = ("index", "title", "notes", "exercise_template_id", "superset_id")
SET = (
    "index",
    "type",
    "weight_kg",
    "reps",
    "distance_meters",
    "duration_seconds",
    "rpe",
    "custom_metric",
)
TEMPLATE = ("id", "title", "primary_muscle_group", "secondary_muscle_groups")


class Trouble(Exception):
    """A problem to show the user. code tells the page what to offer next."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class Stay(HTTPRedirectHandler):
    """Never follow a redirect, which could carry the key to another host."""

    def redirect_request(self, *args):
        return None


def context():
    made = ssl.create_default_context()
    # Python from python.org on a Mac starts with no certificates of its own.
    system = Path("/etc/ssl/cert.pem")
    if not made.cert_store_stats()["x509_ca"] and system.is_file():
        made.load_verify_locations(system)
    return made


def clean(key):
    key = key.strip() if isinstance(key, str) else ""
    if not re.fullmatch(r"[A-Za-z0-9._-]{8,200}", key):
        raise Trouble("key", "That does not look like a Hevy API key.")
    return key


def stored():
    try:
        return clean(json.loads(FILE.read_text())["key"])
    except (OSError, ValueError, KeyError, TypeError, Trouble):
        return None


def keep(key):
    FILE.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    draft = FILE.with_suffix(".new")
    draft.unlink(missing_ok=True)
    # Private from the moment it exists.
    with open(os.open(draft, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
        json.dump({"key": key}, f)
    draft.replace(FILE)


def get(path, key, **query):
    url = API + path + ("?" + urlencode(query) if query else "")
    request = Request(url, headers={"api-key": key, "Accept": "application/json"})
    opener = build_opener(Stay, HTTPSHandler(context=context()))
    try:
        with opener.open(request, timeout=20) as r:
            body = json.load(r)
            sent = r.headers.get("Date")
    except HTTPError as e:
        if e.code in (401, 403):
            raise Trouble(
                "key",
                "Hevy did not accept the key. Keys need Hevy Pro and stop working when revoked.",
            ) from None
        if e.code == 404:
            raise Trouble("missing", "Hevy has nothing there.") from None
        if e.code == 429:
            raise Trouble(
                "wait", "Hevy is limiting requests. Try again in five minutes."
            ) from None
        raise Trouble("hevy", f"Hevy answered with an error ({e.code}).") from None
    except (URLError, TimeoutError, OSError):
        raise Trouble(
            "offline", "Could not reach Hevy. Check your internet connection."
        ) from None
    except ValueError:
        raise Trouble("hevy", "Hevy sent an answer Forma can't read.") from None
    now = int(parsedate_to_datetime(sent).timestamp() * 1000) if sent else None
    return body, now


def pick(row, keys):
    return {k: row[k] for k in keys if row.get(k) is not None}


def workout(row):
    return pick(row, WORKOUT) | {
        "exercises": [
            pick(x, EXERCISE) | {"sets": [pick(s, SET) for s in x.get("sets") or []]}
            for x in row.get("exercises") or []
        ]
    }


def page(data, key):
    kind, number = data["kind"], data["page"]
    if type(number) is not int or not 1 <= number <= 1000:
        raise ValueError("Bad page")
    if kind == "count":
        body, _ = get("/v1/workouts/count", key)
        return {"total": body["workout_count"]}
    if kind == "workouts":
        body, now = get("/v1/workouts", key, page=number, pageSize=10)
        rows = [workout(w) for w in body["workouts"]]
    elif kind == "events":
        since = data["since"]
        if not re.fullmatch(r"\d{4}-\d\d-\d\dT[\d:.]{8,15}Z", since):
            raise ValueError("Bad time")
        body, now = get(
            "/v1/workouts/events", key, page=number, pageSize=10, since=since
        )
        rows = [
            {"type": e["type"], "workout": workout(e["workout"])}
            if e["type"] == "updated"
            else pick(e, ("type", "id", "deleted_at"))
            for e in body["events"]
        ]
    elif kind == "templates":
        body, now = get("/v1/exercise_templates", key, page=number, pageSize=100)
        rows = [pick(t, TEMPLATE) for t in body["exercise_templates"]]
    else:
        raise ValueError("Unknown kind")
    return {kind: rows, "page_count": body["page_count"], "now": now}


def unit(key):
    """The weight unit shown in Hevy. Workouts always arrive in kilograms."""
    try:
        body, _ = get("/v1/user/info", key)
        return "lb" if body["data"]["weight_unit"] == "lbs" else "kg"
    except (Trouble, KeyError, TypeError):
        return None


def answer(path, data):
    """Handle one request from the page. Returns JSON or raises Trouble."""
    if path == "/hevy/status":
        return {"connected": stored() is not None}
    if path == "/hevy/connect":
        key = clean(data.get("key"))
        body, _ = get("/v1/workouts/count", key)
        keep(key)
        return {"connected": True, "workouts": body.get("workout_count")} | {
            "unit": unit(key)
        }
    if path == "/hevy/disconnect":
        FILE.unlink(missing_ok=True)
        return {"connected": False}
    if path == "/hevy/page":
        key = stored()
        if not key:
            raise Trouble("key", "Hevy is not connected.")
        try:
            return page(data, key)
        except Trouble as e:
            # An account or a feed with nothing in it.
            if e.code == "missing" and data["page"] == 1:
                return {data["kind"]: [], "page_count": 0, "now": None}
            raise
        except (KeyError, TypeError, AttributeError):
            raise Trouble("hevy", "Hevy sent an answer Forma can't read.") from None
    raise ValueError("Unknown path")
