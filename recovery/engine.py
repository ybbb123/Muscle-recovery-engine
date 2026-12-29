"""Offline forecast issues. No trained parameters or physiological thresholds ship here."""

from dataclasses import dataclass
from statistics import median

import numpy as np

from .history import attempt, history, registry
from .math import covariance
from .records import (
    UNITS,
    Protocol,
    Revision,
    Session,
    canonical,
    digest,
    fields,
    hours,
    instant,
    integer,
    loads,
    name,
    number,
    require,
)

LEVELS = (0.025, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.975)
CHANNELS = ("direct", "shared", "global_sets")
VERSION = "0.7.0"


def quantiles(values):
    return dict(
        zip(
            map(str, LEVELS),
            np.quantile(values, LEVELS, method="inverted_cdf").tolist(),
        )
    )


@dataclass(frozen=True)
class Issue:
    """Canonical bytes are the locked result. Decoding yields a fresh, disposable copy."""

    raw: str

    @property
    def data(self):
        return loads(self.raw)


def reference(sessions, target):
    values, refs, exclusions = [], [], []
    for s in sessions:
        event, reason = attempt(s, target)
        if not event:
            continue
        ref = [s.id, event.id]
        if reason:
            exclusions.append([ref, reason])
        else:
            refs.append(ref)
            values.append(event.value)
    result = {"n": len(values), "evidence": refs, "exclusions": exclusions}
    if values:
        center = median(values)
        result.update(
            last=values[-1], median=center, mad=median(abs(v - center) for v in values)
        )
    return result, values


def _draws(model, target, seed):
    fields(
        model,
        "version target tau_hours mean covariance noise_sd max_hours max_sets draws",
    )
    name(model["version"])
    require(
        Protocol.parse(model["target"]).compatible(target), "model protocol mismatch"
    )
    n = integer(model["draws"], 100)
    require(n <= 100000, "draw budget exceeded")
    require(
        isinstance(model["mean"], list) and len(model["mean"]) == 4,
        "invalid coefficients",
    )
    mean = [number(x, -100, 100) for x in model["mean"]]
    cov = covariance(model["covariance"], 4)
    noise = number(model["noise_sd"], hi=10)
    number(model["max_hours"], 1e-9)
    integer(model["max_sets"], 1)
    rng = np.random.default_rng(seed)
    beta = rng.multivariate_normal(mean, cov, n, check_valid="raise", method="eigh")
    return beta, rng.normal(0, noise, n)


def _simulate(state, draws, target, seed):
    beta, noise = draws
    log_mu = beta @ np.array([1.0, *(state[k] for k in CHANNELS)])
    # Explicit numerical support. Reject the entire issue rather than clip the tails.
    if np.max(abs(log_mu)) > 25 or np.max(abs(log_mu + noise)) > 25:
        return None, None
    latent = np.exp(log_mu)
    observed = np.exp(log_mu + noise)
    if target.metric == "reps":
        observed = np.random.default_rng([seed, 1]).poisson(observed)
    return latent, observed


def run(snapshot, request):
    """Calculate branches from one frozen origin. All times are absolute."""
    fields(
        request,
        "target times tau_hours mapping",
        "plans model seed coverage_start tolerance_hours",
    )
    target = Protocol.parse(request["target"])
    variants = registry(request["mapping"])
    tau = number(request["tau_hours"], 1e-9)
    tolerance = number(request.get("tolerance_hours", 0))
    seed = integer(request.get("seed", 0))
    times = request["times"]
    require(isinstance(times, list) and times, "missing target times")
    times = [instant(t) for t in times]
    require(
        all(t > snapshot.as_of for t in times) and times == sorted(set(times)),
        "target times must be increasing and after issue",
    )
    coverage = request.get("coverage_start")
    if coverage is not None:
        start = instant(coverage)
        require(
            start <= snapshot.as_of
            and all(s.start >= start for s in snapshot.sessions),
            "invalid coverage boundary",
        )
    model = request.get("model")
    draws = None
    if model is not None:
        require(
            snapshot.scope.domain == "synthetic",
            "illustrative parameters require synthetic partition",
        )
        draws = _draws(model, target, seed)
        require(number(model["tau_hours"], 1e-9) == tau, "kernel mismatch")
    plans = request.get("plans", {})
    require(isinstance(plans, dict) and "rest" not in plans, "rest is reserved")
    branches = {"rest": ()}
    for label, plan in sorted(plans.items()):
        require(isinstance(plan, list), "plan must be an array")
        sessions = tuple(Session.parse(item, planned=True) for item in plan)
        ids = {s.id for s in snapshot.sessions}
        previous = snapshot.as_of
        for s in sessions:
            require(
                s.id not in ids and previous < s.start and s.end < times[-1],
                "duplicate, overlapping or out-of-window plan",
            )
            require(
                not any(s.start <= t <= s.end for t in times), "target overlaps plan"
            )
            require(s.timing == "exact", "plans require explicit timing")
            previous = s.end
            ids.add(s.id)
        branches[name(label)] = sessions
    baseline, values = reference(snapshot.sessions, target)
    common = []
    if target.variant not in variants:
        common.append("UNKNOWN_VARIANT")
    if "unknown" in (target.protocol, target.side, target.basis):
        common.append("INCOMPLETE_PROTOCOL")
    if target.endpoint in ("cap", "unknown"):
        common.append("CENSORED_OR_UNKNOWN_ENDPOINT")
    if snapshot.scope.domain == "provider":
        common.append("PROVIDER_HISTORY_ONLY")
    if not model and not values:
        common.append("NO_COMPARABLE_HISTORY")
    result = []
    for at in times:
        horizon = hours(at, snapshot.as_of)
        rest_state = rest_draws = None
        for label, plan in branches.items():
            active = tuple(s for s in plan if s.end < at)
            features = history(snapshot.sessions + active, target, variants, tau, at)
            state = features["discounted"]
            if label == "rest":
                rest_state = state
            features["change_from_rest"] = {
                k: state[k] - rest_state[k] for k in CHANNELS
            }
            if coverage is None:
                features["flags"].append("LEFT_CENSORED_HISTORY")
            reasons = common.copy()
            if model:
                reasons.extend(features["flags"])
                if (
                    horizon > model["max_hours"]
                    or features["counts"]["global_sets"] > model["max_sets"]
                ):
                    reasons.append("OUTSIDE_MODEL_SUPPORT")
            elif active:
                reasons.append("NO_VALIDATED_DOSE_RESPONSE")
            if "AMBIGUOUS_SESSION_ORDER" in features["flags"] and not model:
                reasons.append("AMBIGUOUS_SESSION_ORDER")
            if "SESSION_TIME_PROXY" in features["flags"] and not model:
                reasons.append("SESSION_TIME_PROXY")
            item = {
                "schema": 1,
                "engine": VERSION,
                "scope": snapshot.scope,
                "snapshot": snapshot.fingerprint,
                "issued_at": snapshot.as_of,
                "available_by": snapshot.available_by,
                "scenario": label,
                "at": at,
                "horizon_hours": horizon,
                "tolerance_hours": tolerance,
                "target": request["target"],
                "unit": UNITS[target.metric],
                "mapping": request["mapping"]["version"],
                "request_hash": digest(request),
                "baseline": baseline,
                "history": features,
                "reasons": reasons,
                "status": "unsupported",
                "calibration_scope": None,
                "validated": False,
                "distribution": None,
                "estimate": None,
                "quantiles": None,
                "model": None,
                "latent_delta": None,
                "local_readiness": None,
                "local_reason": "NO_INDEPENDENT_LOCAL_PROBE",
            }
            if not reasons and model:
                latent, observations = _simulate(state, draws, target, seed)
                if label == "rest":
                    rest_draws = latent
                if latent is None or rest_draws is None:
                    reasons.append("DRAW_OUTSIDE_NUMERICAL_SUPPORT")
                else:
                    q = quantiles(observations)
                    item.update(
                        status="synthetic_simulation",
                        distribution="simulated_observations",
                        model=model["version"],
                        seed=seed,
                        quantiles=q,
                        estimate=q["0.5"],
                        latent_delta=quantiles(latent - rest_draws),
                    )
            elif not reasons:
                # Historical distribution is an evaluation baseline, never calibrated uncertainty.
                q = quantiles(values)
                item.update(
                    status="offline_baseline",
                    distribution="historical_empirical",
                    model="empirical_median_v1",
                    estimate=q["0.5"],
                    quantiles=q,
                )
            item["id"] = digest(item)
            result.append(Issue(canonical(item)))
    return tuple(result)


def score(issue, observation):
    """Score an explicitly linked, subsequently received session. No model mutation."""
    data = issue.data
    key = data.pop("id")
    require(key == digest(data), "altered forecast")
    require(data["scope"]["domain"] != "provider", "provider scoring prohibited")
    r = Revision.parse(observation)
    require(canonical(r.scope) == canonical(data["scope"]), "partition violation")
    issued = instant(data["issued_at"])
    require(
        r.session and r.session.start > issued and r.available > issued,
        "not a future session",
    )
    require(r.revision == 1, "correction requires adjudication")
    target = Protocol.parse(data["target"])
    event, reason = attempt(r.session, target)
    if data["estimate"] is None:
        reason = "UNSUPPORTED"
    elif data["scenario"] != "rest":
        reason = "PLAN_ADHERENCE_UNVERIFIED"
    elif r.session.timing != "exact":
        reason = "SESSION_TIME_PROXY"
    elif event and abs(hours(event.at, instant(data["at"]))) > data["tolerance_hours"]:
        reason = "OUTSIDE_WINDOW"
    record = {
        "issue": key,
        "observation": digest(r.raw),
        "reason": reason,
        "error": None,
    }
    if not reason:
        error = data["estimate"] - event.value
        q = data["quantiles"]
        bands = {}
        for level, lo, hi in (
            (50, "0.25", "0.75"),
            (80, "0.1", "0.9"),
            (90, "0.05", "0.95"),
            (95, "0.025", "0.975"),
        ):
            width = q[hi] - q[lo]
            miss = max(q[lo] - event.value, event.value - q[hi], 0)
            bands[str(level)] = {
                "inside": miss == 0,
                "width": width,
                "interval_score": width + 200 * miss / (100 - level),
            }
        record.update(
            error=error,
            absolute_error=abs(error),
            squared_error=error**2,
            last_absolute_error=(
                abs(data["baseline"]["last"] - event.value)
                if data["baseline"]["n"]
                else None
            ),
            inside90=q["0.05"] <= event.value <= q["0.95"],
            bands=bands,
            comparator_absolute_errors={
                method: abs(pred - event.value)
                for method, pred in data.get("comparators", {}).items()
            },
        )
    return record
