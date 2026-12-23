"""Action routing and distinct-set impulse histories, independent of prediction."""

from .math import decay
from .records import fields, hours, name, require


def registry(mapping):
    fields(mapping, "version variants")
    name(mapping["version"])
    require(isinstance(mapping["variants"], dict), "invalid variants")
    for key, links in mapping["variants"].items():
        name(key)
        require(isinstance(links, list) and links, "missing actions")
        seen = set()
        for link in links:
            fields(link, "id actions display", "regions")
            name(link["id"])
            require(link["id"] not in seen, "duplicate anatomical link")
            seen.add(link["id"])
            regions = link.get("regions", {})
            require(isinstance(regions, dict), "invalid region map")
            for area, sides in regions.items():
                name(area)
                fields(sides, "L R")
                for code in sides.values():
                    name(code)
            require(
                link["display"] in ("primary", "secondary", "support"), "invalid role"
            )
            require(
                isinstance(link["actions"], list) and link["actions"], "invalid actions"
            )
            for action in link["actions"]:
                name(action)
    return mapping["variants"]


def actions(links):
    return {action for link in links for action in link["actions"]}


def relevant(p, q):
    return p.side == q.side or "both" in (p.side, q.side)


def attempt(session, target):
    """First work attempt by variant and side. Never skip a deviating first set."""
    for event in session.sets:
        p = event.protocol
        if p.variant != target.variant or not (
            relevant(p, target) or p.side == "unknown"
        ):
            continue
        if event.kind == "warmup":
            continue
        if event.kind == "test" and target.metric == "reps":
            continue
        if event.kind == "work" and target.metric != "reps":
            continue
        if event.kind == "drop":
            return event, "PROTOCOL_DEVIATION"
        if event.kind == "unknown":
            return event, "AMBIGUOUS_ORDER"
        if not p.compatible(target):
            return event, "PROTOCOL_DEVIATION"
        if event.status != "completed":
            return event, event.status.upper()
        return event, None
    return None, "NO_ATTEMPT"


def history(sessions, target, variants, tau, at):
    """One parent contributes once per channel irrespective of links or sides."""
    wanted = actions(variants.get(target.variant, []))
    evidence, regions, unmapped, shared_actions = {}, {}, [], {}
    events, flags = [], set()
    latest_end = None
    for s in sorted(sessions, key=lambda s: s.start):
        if latest_end is not None and s.start <= latest_end:
            flags.add("AMBIGUOUS_SESSION_ORDER")
        latest_end = max(s.end, latest_end or s.end)
        if s.timing == "session_proxy":
            flags.add("SESSION_TIME_PROXY")
        for event in s.sets:
            if event.at > at:
                continue
            p = event.protocol
            ref = (s.id, event.id)
            if event.status in ("interrupted", "missing") or event.kind == "unknown":
                flags.add("INCOMPLETE_EXPOSURE")
            if event.status == "missing":
                continue
            if p.side == "unknown":
                flags.add("UNKNOWN_SIDE")
            links = variants.get(p.variant, [])
            if not links:
                unmapped.append(ref)
            for link in links:
                for side in ("L", "R") if p.side == "both" else (p.side,):
                    key = (link["id"], side, link["display"])
                    regions.setdefault(key, set()).add(ref)
            direct = p.variant == target.variant and relevant(p, target)
            common = (
                wanted & actions(links) if relevant(p, target) and not direct else set()
            )
            for action in common:
                shared_actions.setdefault(action, []).append(ref)
            events.append((event.at, ref, direct, bool(common), event))

    state = {"direct": 0.0, "shared": 0.0, "global_sets": 0.0}
    previous = None
    counts = {k: 0 for k in state}
    missing = {"rpe": 0, "reported_rir": 0, "load": 0}
    reps = planned_reps = unspecified_reps = 0
    direct_loads = []
    for time, ref, direct, shared, event in sorted(events, key=lambda row: row[0]):
        factor = decay(hours(time, previous), tau) if previous else 1.0
        for channel, active in zip(state, (direct, shared, True)):
            state[channel] = state[channel] * factor + active
            counts[channel] += int(active)
            if active:
                evidence.setdefault(channel, []).append(ref)
        previous = time
        missing["rpe"] += event.rpe is None
        missing["reported_rir"] += event.reported_rir is None
        missing["load"] += event.protocol.basis == "unknown"
        if event.protocol.metric == "reps":
            if event.status == "planned":
                planned_reps += event.value or 0
                unspecified_reps += event.value is None
            else:
                reps += event.value
            if direct:
                p = event.protocol
                direct_loads.append(
                    {
                        "ref": ref,
                        "kg": p.kg,
                        "basis": p.basis,
                        "side": p.side,
                        "status": event.status,
                        "reps": event.value,
                        "target_rir": p.target_rir,
                        "reported_rir": event.reported_rir,
                        "rpe": event.rpe,
                        "hours_before_target": hours(at, time),
                    }
                )
    if previous:
        for channel in state:
            state[channel] *= decay(hours(at, previous), tau)
    if unmapped:
        flags.add("UNMAPPED_EXPOSURE")
    return {
        "counts": counts,
        "discounted": state,
        "tau_hours": tau,
        "known_reps": reps,
        "planned_reps": planned_reps,
        "unspecified_plan_sets": unspecified_reps,
        "direct_sets": direct_loads,
        "missing": missing,
        "evidence": evidence,
        "shared_actions": shared_actions,
        "unmapped": unmapped,
        "flags": sorted(flags),
        "involvement": [
            {"region": k, "side": s, "role": r, "sets": sorted(refs)}
            for (k, s, r), refs in sorted(regions.items())
        ],
        "hours_since_last_set": hours(at, previous) if previous else None,
        "hours_since_workout": hours(at, latest_end) if latest_end else None,
    }
