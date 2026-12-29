"""Exploratory leave-one-person-out tests. Only aggregate output."""
from pathlib import Path
import sys
from itertools import combinations
import numpy as np
from scipy.optimize import nnls
from scipy.special import ndtr, ndtri

from data import change, cohorts

GRID = [3, 6, 12, 24, 48, 72, 120, 168, 336, 720]


def curve(t, target, size):
    # Search positive decay constants. Solve amplitudes on training means only.
    def fit(taus):
        basis = np.exp(-np.outer(t, 1 / np.array(taus)))
        weights, loss = nnls(basis, -target)
        return loss, -basis @ weights
    return min(map(fit, combinations(GRID, size)), key=lambda x: x[0])[1]


def conditional(x, history, shrink=.25):
    # x: training people by [available history..., target].
    # Diagonal shrinkage is invariant to changing units of any history column.
    mean = x.mean(0)
    cov = np.atleast_2d(np.cov(x.T))
    cov = (1 - shrink)*cov + shrink*np.diag(cov.diagonal())
    weights = np.linalg.pinv(cov[:-1, :-1], hermitian=True) @ cov[:-1, -1]
    pred = mean[-1] + (history - mean[:-1]) @ weights
    return pred, np.sqrt(max(1e-10, cov[-1, -1] - cov[-1, :-1] @ weights))


def random_intercept(train, earlier):
    """Method-of-moments random intercept plus exchangeable observation noise."""
    n, k = train.shape
    assert n > 1 and k == len(earlier) + 1 and k > 1
    mu = train.mean(axis=0)
    cov = np.cov(train.T)
    total = np.trace(cov)/k
    shared = np.clip((cov.sum()-np.trace(cov))/(k*(k-1)), 0, total)
    noise = max(total-shared, 1e-10)
    gain = shared/(noise+len(earlier)*shared)
    mean = mu[-1] + gain*(earlier-mu[:-1]).sum()
    return mean, np.sqrt(noise*(1+gain))


def forecast(train, earlier, pain_train, pain_earlier, t):
    # Targets in train include the *other participants'* later observations.
    j = len(earlier)
    mu = train.mean(0)
    sd = train[:, j].std(ddof=1)
    predictions = {
        "zero": 0, "last": earlier[-1], "frozen": mu[j],
        "median": np.median(train[:, j]),
        "exp": curve(t, mu, 1)[j], "dual": curve(t, mu, 2)[j],
        "offset": mu[j] + earlier[-1] - mu[j-1],
    }
    out = {k: (v, sd) for k, v in predictions.items()}
    out["intercept"] = random_intercept(train[:, :j+1], earlier)
    for name, shrink in [("weak", .05), ("update", .25), ("strong", .75)]:
        out[name] = conditional(train[:, :j+1], earlier, shrink)
    for name, x, h in [("soreness", pain_train[:, :j], pain_earlier),
                        ("both", np.c_[pain_train[:, :j], train[:, :j]],
                         np.r_[pain_earlier, earlier])]:
        out[name] = conditional(np.c_[x, train[:, j]], h)
    return out


def report(tag, actual, rows, base, native=None):
    # Each row = one person, including all their scored horizons.
    y = np.atleast_2d(actual)
    assert y.size == len(rows) and all(set(r) == set(rows[0]) for r in rows)
    ix = np.random.default_rng(731).integers(0, len(y), (10000, len(y)))
    errors = {k: np.array([r[k][0] for r in rows]).reshape(y.shape)-y for k in rows[0]}
    for key, err in errors.items():
        sd = np.array([r[key][1] for r in rows]).reshape(y.shape)
        z = err / sd
        phi = np.exp(-z*z/2)/np.sqrt(2*np.pi)
        crps = sd * (z*(2*ndtr(z)-1) + 2*phi - 1/np.sqrt(np.pi))
        diff = (abs(err) - abs(errors[base])).mean(axis=1)
        lo, hi = np.quantile(diff[ix].mean(1), [.025, .975])
        stats = [abs(err).mean(), np.sqrt((err**2).mean()), diff.mean(), lo, hi,
                 crps.mean(), (.5*z*z + np.log(sd*np.sqrt(2*np.pi))).mean()]
        for level in (.5, .8, .9, .95):
            q = ndtri((1+level)/2)
            stats.extend([100*(abs(z) <= q).mean(), 2*q*sd.mean()])
        assert np.isfinite(stats).all()
        scale = '-' if native is None else f'{(abs(err)*native[:,None]/100).mean():.3f}'
        print(','.join([tag, key, str(len(y)), str(y.size), *(f'{v:.3f}' for v in stats), scale]))


def rolling(tag, t, x, pain):
    y = change(x)
    rows = []
    for i in range(len(y)):
        keep = np.arange(len(y)) != i
        for j in range(1, len(t)):
            rows.append(forecast(y[keep], y[i, :j], pain[keep], pain[i, :j], t))
    report(tag, y[:, 1:], rows, "frozen", x[:, 0] if tag != "W" else None)
    for j, hour in enumerate(t[1:]):
        report(tag + "_" + str(hour), y[:, j+1:j+2],
               rows[j::len(t)-1], "frozen", x[:, 0] if tag != "W" else None)


def repeat(a, b):
    # Before observing any post-exercise test in bout two.
    rows = []
    for i in range(len(a)):
        keep = np.arange(len(a)) != i
        for j in range(a.shape[1]):
            b2 = b[keep, j]
            sd = b2.std(ddof=1)
            rows.append({
                "frozen": (b2.mean(), sd),
                "repeat": (a[i,j], sd),
                "offset": (b2.mean() + a[i,j] - a[keep,j].mean(), sd),
                "matched": conditional(np.c_[a[keep,j], b2], a[i, j:j+1]),
                "profile": conditional(np.c_[a[keep], b2], a[i]),
            })
    report("H1_to_H2", b, rows, "frozen")


def transfer(tag, source, target):
    # Both studies have 48 and 72 h knee extension data. No target-study fitting.
    rows = []
    sd = source[:,1].std(ddof=1)
    for earlier in target[:,0]:
        rows.append({"zero": (0,sd), "last": (earlier,sd),
                     "frozen": (source[:,1].mean(),sd),
                     "offset": (earlier + np.diff(source).mean(),sd),
                     "update": conditional(source, np.array([earlier]))})
    report(tag, target[:,1:], rows, "frozen")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    studies = cohorts(Path(sys.argv[1]))
    print("test,method,n,points,mae,rmse,delta_mae,low,high,crps,nlpd,c50,w50,c80,w80,c90,w90,c95,w95,mae_Nm")
    for k in ("H1", "H2", "M", "W"):
        rolling(k, *studies[k])
    a,b,m,w = [change(studies[k][1]) for k in ("H1","H2","M","W")]
    repeat(a,b)
    transfer("M_to_W",m[:,:2],w[:,1:])
    transfer("W_to_M",w[:,1:],m[:,:2])
