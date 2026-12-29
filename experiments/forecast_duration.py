"""Single pending fit20 set. Runs locally, without reading evaluation labels."""

import argparse
import json
from dataclasses import dataclass
from datetime import date
from math import isfinite
from pathlib import Path

import numpy as np
import polars as pl

from .duration_benchmark import CHOSEN, ROUNDS, intervals, prepare, radii
from .fit20 import VARIANTS, anchored, design, residual_model
from .fit20_data import MACHINES

FEATURES = VARIANTS[CHOSEN]


def positive(value):
    return type(value) in (int, float) and isfinite(value) and value > 0


def pending(machine, day, kg, history):
    """One adult, one machine, earlier dated observations only."""
    if type(machine) is not int or machine not in MACHINES:
        raise ValueError("Choose fit20 machine 1001, 3001 or 5001")
    if len(history) < 6:
        raise ValueError("Need at least six earlier observations on this machine")
    target = date.fromisoformat(day)

    def row(when, load, duration):
        if not positive(load) or (load > 200 if machine == 1001 else load >= 116):
            raise ValueError("Load outside study bounds")
        return ("local", machine, when, float(load), duration)

    records = []
    for stamp, weight, y in history:
        when = date.fromisoformat(stamp)
        if when >= target or not positive(y):
            raise ValueError("Expected a strictly earlier date and positive duration")
        records.append(row(when, weight, float(y)))
    records.append(row(target, kg, None))
    frame = pl.DataFrame(
        records, schema=["person", "machine", "day", "kg", "y"], orient="row"
    )
    return design(frame).tail(1)


@dataclass
class DurationModel:
    regressor: object
    widths: np.ndarray

    @classmethod
    def fit_reference(cls):
        train, _ = prepare("train")
        reg = residual_model(train, FEATURES, ROUNDS)
        cal, _ = prepare("cal")
        return cls(reg, radii(cal, anchored(reg, cal, FEATURES)))

    def forecast(self, query):
        pred = anchored(self.regressor, query, FEATURES)
        lower, upper = intervals(query, pred, self.widths)
        return {
            "endpoint": "fit20 exerciseDuration, recorded units",
            "prediction": float(pred[0]),
            "empirical_80_percent_interval": [float(lower[0]), float(upper[0])],
            "prior_observations": int(query["n"][0]),
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    query = pending(**json.loads(args.input.read_text()))
    print(json.dumps(DurationModel.fit_reference().forecast(query), indent=2))
