"""Strict, transport-independent input. The source adapter owns identity and consent."""

import json
import math
import re
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from hashlib import sha256

UNITS = {"reps": "reps", "velocity": "m/s", "torque": "N.m"}
BASES = ("total", "per_hand", "added", "assisted", "machine", "bodyweight", "unknown")


class Invalid(ValueError):
    """A rejected record, never silently repaired."""


def require(ok, message):
    if not ok:
        raise Invalid(message)


def fields(obj, required, optional=""):
    require(isinstance(obj, dict), "expected an object")
    require(set(required.split()) <= obj.keys(), "missing field in " + required)
    require(obj.keys() <= set((required + " " + optional).split()), "unexpected field")


def name(x):
    require(
        isinstance(x, str) and 0 < len(x) <= 160 and x == x.strip(),
        "invalid identifier",
    )
    return x


def number(x, lo=0, hi=1e9):
    require(
        type(x) in (int, float) and lo <= x <= hi and math.isfinite(x), "invalid number"
    )
    return float(x)


def integer(x, minimum=0):
    require(type(x) is int and minimum <= x <= 2**53 - 1, "invalid integer")
    return x


def instant(s):
    require(
        isinstance(s, str)
        and re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)",
            s,
        )
        and not s.endswith("-00:00"),
        "expected RFC3339 with a known offset",
    )
    try:
        return datetime.fromisoformat(s).astimezone(UTC)
    except (ValueError, OverflowError) as error:
        raise Invalid("invalid time") from error


def hours(later, earlier):
    return (later - earlier).total_seconds() / 3600


def canonical(x):
    def encode(v):
        return v.isoformat() if isinstance(v, datetime) else asdict(v)

    return json.dumps(
        x, sort_keys=True, separators=(",", ":"), allow_nan=False, default=encode
    )


def digest(x):
    return sha256(canonical(x).encode()).hexdigest()


def unique(pairs):
    result = dict(pairs)
    require(len(pairs) == len(result), "duplicate JSON field")
    return result


def loads(raw):
    return json.loads(
        raw, object_pairs_hook=unique, parse_constant=lambda _: number(None)
    )


@dataclass(frozen=True)
class Scope:
    domain: str
    partition: str
    epoch: int

    def __post_init__(self):
        require(
            self.domain in ("manual", "provider", "synthetic", "research"),
            "unknown domain",
        )
        name(self.partition)
        integer(self.epoch)

    @classmethod
    def parse(cls, obj):
        fields(obj, "domain partition epoch")
        return cls(obj["domain"], obj["partition"], obj["epoch"])


@dataclass(frozen=True)
class Protocol:
    variant: str
    protocol: str
    side: str
    basis: str
    kg: float | None
    metric: str
    endpoint: str
    target_rir: float | None

    @classmethod
    def parse(cls, obj):
        fields(
            obj, "variant protocol side basis load unit metric endpoint", "target_rir"
        )
        basis, load, unit = obj["basis"], obj["load"], obj["unit"]
        require(
            basis in BASES and obj["side"] in ("L", "R", "both", "unknown"),
            "invalid basis/side",
        )
        if load is None:
            require(
                unit is None and basis in ("bodyweight", "unknown"),
                "missing load or units",
            )
            kg = None
        else:
            require(unit in ("kg", "lb") and basis != "bodyweight", "invalid mass unit")
            kg = number(load) * (0.45359237 if unit == "lb" else 1)
        metric, endpoint = name(obj["metric"]), obj["endpoint"]
        require(metric in UNITS, "unknown outcome")
        require(
            endpoint in ("rir", "failure", "cap", "unknown", "test"), "unknown endpoint"
        )
        require((metric == "reps") == (endpoint != "test"), "inconsistent endpoint")
        rir = obj.get("target_rir")
        if endpoint == "rir":
            rir = number(rir, hi=1000)
        else:
            require(rir is None, "unexpected RIR target")
        return cls(
            name(obj["variant"]),
            name(obj["protocol"]),
            obj["side"],
            basis,
            kg,
            metric,
            endpoint,
            rir,
        )

    def compatible(self, other):
        # Avoid comparing unrounded floating point lb and kg conversions for equality.
        a, b = asdict(self), asdict(other)
        x, y = a.pop("kg"), b.pop("kg")
        return a == b and (
            x == y
            or (None not in (x, y) and math.isclose(x, y, rel_tol=0, abs_tol=1e-8))
        )


@dataclass(frozen=True)
class Set:
    id: str
    at: datetime
    protocol: Protocol
    kind: str
    value: float | int | None
    status: str
    rpe: float | None
    reported_rir: float | None


@dataclass(frozen=True)
class Session:
    id: str
    start: datetime
    end: datetime
    timing: str
    sets: tuple[Set, ...]

    @classmethod
    def parse(cls, obj, planned=False):
        fields(obj, "id start end timing sets")
        start, end = instant(obj["start"]), instant(obj["end"])
        timing = obj["timing"]
        require(
            timing in ("exact", "session_proxy") and start <= end, "invalid interval"
        )
        require(isinstance(obj["sets"], list) and obj["sets"], "empty session")
        seen, events = set(), []
        previous = start
        for row in obj["sets"]:
            fields(
                row,
                "id at protocol kind" + ("" if planned else " value status"),
                "planned_reps" if planned else "rpe reported_rir",
            )
            key = name(row["id"])
            require(key not in seen, "duplicate set position")
            seen.add(key)
            at = instant(row["at"])
            require(previous <= at <= end, "unordered or out-of-session set")
            require(
                timing != "session_proxy" or at == end, "proxy must use session end"
            )
            previous = at
            p = Protocol.parse(row["protocol"])
            kind = row["kind"]
            require(
                kind in ("work", "warmup", "drop", "test", "unknown"),
                "unknown set kind",
            )
            require((kind == "test") == (p.metric != "reps"), "wrong metric for set")
            status = row.get("status", "planned")
            value = row.get("value")
            if planned and "planned_reps" in row:
                require(p.metric == "reps", "planned reps require a count protocol")
                value = integer(row["planned_reps"], 1)
            if not planned:
                require(
                    status
                    in (
                        "completed",
                        "censored",
                        "interrupted",
                        "unverified",
                        "missing",
                    ),
                    "invalid status",
                )
                if status == "missing":
                    require(value is None, "missing result must be null")
                elif p.metric == "reps":
                    integer(value)
                else:
                    number(value, 1e-9)
            effort = [
                None if row.get(k) is None else number(row[k], hi=limit)
                for k, limit in (("rpe", 10), ("reported_rir", 1000))
            ]
            events.append(Set(key, at, p, kind, value, status, *effort))
        return cls(name(obj["id"]), start, end, timing, tuple(events))


@dataclass(frozen=True)
class Revision:
    scope: Scope
    id: str
    revision: int
    available: datetime
    session: Session | None
    raw: str

    @classmethod
    def parse(cls, obj):
        fields(obj, "schema scope id revision available_at session")
        require(integer(obj["schema"]) == 1, "unsupported schema")
        scope = Scope.parse(obj["scope"])
        available = instant(obj["available_at"])
        session = None if obj["session"] is None else Session.parse(obj["session"])
        if session:
            require(
                session.id == obj["id"] and session.end <= available,
                "session identity or availability mismatch",
            )
        return cls(
            scope,
            name(obj["id"]),
            integer(obj["revision"], 1),
            available,
            session,
            canonical(obj),
        )


@dataclass(frozen=True)
class Snapshot:
    scope: Scope
    as_of: datetime
    available_by: datetime
    sessions: tuple[Session, ...]
    fingerprint: str


def project(scope, records, as_of, available_by=None):
    cutoff = as_of if available_by is None else available_by
    require(
        isinstance(scope, Scope)
        and all(
            isinstance(t, datetime) and t.utcoffset() is not None
            for t in (as_of, cutoff)
        ),
        "invalid snapshot clock or scope",
    )
    require(cutoff <= as_of, "future availability cutoff")
    latest, versions = {}, {}
    for r in records:
        require(r.scope == scope, "partition violation")
        if r.available > cutoff:
            continue
        key = r.id, r.revision
        require(versions.setdefault(key, r.raw) == r.raw, "conflicting revision")
        if r.id not in latest or latest[r.id].revision < r.revision:
            latest[r.id] = r
    sessions = tuple(
        sorted(
            (r.session for r in latest.values() if r.session),
            key=lambda s: (s.start, s.end, s.id),
        )
    )
    identity = [scope, as_of, cutoff, [latest[k].raw for k in sorted(latest)]]
    return Snapshot(scope, as_of, cutoff, sessions, digest(identity))


def corrected_history(scope, records, as_of, available_by):
    """Reconstruct what was true at issue using subsequently received corrections.

    Used only to mark stale issues. Never feed this result into an as-issued fit.
    """
    latest = {}
    for row in records:
        require(row.scope == scope, "partition violation")
        if row.available <= available_by and (
            row.id not in latest or latest[row.id].revision < row.revision
        ):
            latest[row.id] = row
    return tuple(
        sorted(
            (
                r.session
                for r in latest.values()
                if r.session and r.session.end <= as_of
            ),
            key=lambda s: (s.start, s.end, s.id),
        )
    )
