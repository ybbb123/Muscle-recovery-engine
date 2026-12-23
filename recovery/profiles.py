"""Held-participant evaluation of same-protocol, paired standardised tests."""

from statistics import NormalDist

import numpy as np

from .engine import LEVELS, VERSION, Issue
from .math import conditional
from .records import (
    UNITS,
    Protocol,
    canonical,
    digest,
    fields,
    hours,
    instant,
    name,
    number,
    require,
)


def profile_quantiles(ratios, history, pre):
    """Positive log-ratio predictive family for a fixed protocol and horizon."""
    x = np.asarray(ratios, float)
    h = np.asarray(history, float)
    require((x > 0).all() and ((h > 0) | np.isnan(h)).all(), "nonpositive test ratio")
    mu, sigma = conditional(np.log(x), np.log(h))
    q = {
        str(level): float(pre * np.exp(mu + sigma * NormalDist().inv_cdf(level)))
        for level in LEVELS
    }
    require(
        all(np.isfinite(v) and v > 0 for v in q.values()), "invalid forecast support"
    )
    return q


def paired(snapshot, target, at, panel, baseline, bout_end, observed):
    """Panel rows are independent training participants' post/pre ratios at fixed hours.

    baseline and observed values are references [session_id, set_id] in the snapshot.
    The caller is responsible for approved, disjoint cohorts and protocol equivalence.
    """
    require(
        snapshot.scope.domain in ("research", "synthetic"), "research or synthetic only"
    )
    fields(
        panel, "version domain protocol hours participants ratios available_at evidence"
    )
    require(panel["domain"] == snapshot.scope.domain, "panel domain mismatch")
    name(panel["version"])
    name(panel["evidence"])
    require(
        instant(panel["available_at"]) <= snapshot.available_by, "future training panel"
    )
    p = Protocol.parse(target)
    require(
        p.metric != "reps"
        and p.compatible(Protocol.parse(panel["protocol"]))
        and "unknown" not in (p.basis, p.side, p.variant, p.protocol),
        "incompatible test",
    )
    people = [name(i) for i in panel["participants"]]
    require(
        snapshot.scope.partition not in people
        and len(set(people)) == len(people)
        and len(people) >= 3,
        "non-independent training panel",
    )
    grid = [number(t) for t in panel["hours"]]
    require(grid and grid == sorted(set(grid)), "invalid panel grid")
    matrix = np.array([[number(y, 1e-8, 1e6) for y in row] for row in panel["ratios"]])
    require(matrix.shape == (len(people), len(grid)), "inconsistent panel shape")
    origin, when = instant(bout_end), instant(at)
    require(origin <= snapshot.as_of < when, "invalid forecast origin")
    elapsed = hours(when, origin)
    events = {
        (s.id, e.id): e
        for s in snapshot.sessions
        if s.timing == "exact"
        for e in s.sets
    }

    def read(ref):
        event = events.get(tuple(ref))
        require(
            event
            and event.protocol.compatible(p)
            and event.status == "completed"
            and event.kind == "test",
            "incompatible or unavailable probe",
        )
        return event

    pre = read(baseline)
    require(pre.at < origin, "pre-test must precede bout end")
    known = {}
    for ref in observed:
        event = read(ref)
        time = hours(event.at, origin)
        require(
            time in grid and time not in known and time < elapsed,
            "unsupported earlier probe",
        )
        known[time] = event.value / pre.value
    result = {
        "schema": 1,
        "engine": VERSION,
        "scope": snapshot.scope,
        "snapshot": snapshot.fingerprint,
        "issued_at": snapshot.as_of,
        "available_by": snapshot.available_by,
        "scenario": "rest",
        "at": when,
        "horizon_hours": hours(when, snapshot.as_of),
        "hours_since_bout": elapsed,
        "tolerance_hours": 0,
        "target": target,
        "unit": UNITS[p.metric],
        "model": panel["version"],
        "panel": digest(panel),
        "evidence": [baseline, *observed],
        "calibration_scope": None,
        "validated": False,
        "distribution": None,
        "baseline": {
            "n": 1,
            "last": pre.value * known.get(max(known, default=None), 1.0),
            "pre": pre.value,
        },
        "status": "unsupported",
        "reasons": [],
        "estimate": None,
        "quantiles": None,
    }
    if elapsed not in grid:
        result["reasons"].append("UNSUPPORTED_HORIZON")
    else:
        j = grid.index(elapsed)
        h = np.array([known.get(t, np.nan) for t in grid[:j]])
        q = profile_quantiles(matrix[:, : j + 1], h, pre.value)
        comparisons = {
            "unchanged": pre.value,
            "last": result["baseline"]["last"],
            "frozen_mean": float(matrix[:, j].mean() * pre.value),
            "frozen_median": float(np.median(matrix[:, j]) * pre.value),
        }
        if known:
            k = grid.index(max(known))
            comparisons["offset"] = float(
                pre.value * (known[grid[k]] + (matrix[:, j] - matrix[:, k]).mean())
            )
        result.update(
            status="offline_profile",
            distribution="conditional_log_normal",
            estimate=q["0.5"],
            quantiles=q,
            comparators=comparisons,
        )
    result["id"] = digest(result)
    return Issue(canonical(result))
