"""Numerical reference routines. No assumed biological rates."""

from math import exp, expm1

import numpy as np

from .records import number, require


def decay(dt, tau):
    return exp(-number(dt) / number(tau, 1e-9))


def continuous(rate, duration, tau):
    """Constant input per hour over a finished interval, evaluated at its end."""
    return number(rate) * number(tau, 1e-9) * -expm1(-number(duration) / tau)


def covariance(matrix, size):
    cov = np.asarray(matrix, dtype=float)
    require(
        cov.shape == (size, size)
        and np.isfinite(cov).all()
        and np.allclose(cov, cov.T, rtol=0, atol=1e-12),
        "invalid covariance",
    )
    cov = (cov + cov.T) / 2
    require(np.linalg.eigvalsh(cov).min() >= -1e-12, "indefinite covariance")
    return cov


def conditional(train, history, shrink=0.25):
    """Phase 5 Gaussian conditioning. Omit missing history dimensions, target last."""
    x = np.asarray(train, dtype=float)
    h = np.asarray(history, dtype=float)
    require(
        x.ndim == 2
        and len(x) >= 2
        and h.shape == (x.shape[1] - 1,)
        and np.isfinite(x).all()
        and not np.isinf(h).any(),
        "invalid profile",
    )
    shrink = number(shrink, hi=1)
    use = ~np.isnan(h)
    x = x[:, np.r_[use, True]]
    mean = x.mean(0)
    cov = np.atleast_2d(np.cov(x.T))
    cov = (1 - shrink) * cov + shrink * np.diag(cov.diagonal())
    if not use.any():
        return mean[-1], np.sqrt(max(1e-10, cov[-1, -1]))
    weights = np.linalg.pinv(cov[:-1, :-1], hermitian=True) @ cov[:-1, -1]
    pred = mean[-1] + (h[use] - mean[:-1]) @ weights
    return pred, np.sqrt(max(1e-10, cov[-1, -1] - cov[-1, :-1] @ weights))


def joseph(mean, cov, design, residual, variance):
    """Single independent linear observation. Residual is y minus frozen baseline."""
    m, x = np.asarray(mean, float), np.asarray(design, float)
    require(
        m.ndim == 1
        and len(m)
        and m.shape == x.shape
        and np.isfinite(m).all()
        and np.isfinite(x).all(),
        "invalid state",
    )
    p = covariance(cov, len(m))
    r = number(variance, 1e-12)
    gain = p @ x / (x @ p @ x + r)
    a = np.eye(len(m)) - np.outer(gain, x)
    posterior = a @ p @ a.T + r * np.outer(gain, gain)
    if isinstance(residual, np.generic):
        residual = residual.item()
    return m + gain * (number(residual, -1e9) - x @ m), covariance(posterior, len(m))
