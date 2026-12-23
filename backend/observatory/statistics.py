"""Close-to-close event studies and expanding-window validation. No inferred causality."""

from math import isfinite
from statistics import mean, pstdev
from random import Random
from datetime import date
from pydantic import BaseModel, Field, model_validator


class Price(BaseModel):
    day: date
    value: float = Field(gt=0, allow_inf_nan=False)
    benchmark: float = Field(gt=0, allow_inf_nan=False)


class Study(BaseModel):
    observations: list[Price] = Field(min_length=7, max_length=1000)
    event: date
    window: int = Field(default=3, ge=3, le=120)

    @model_validator(mode="after")
    def ordered(self):
        days = [p.day for p in self.observations]
        if days != sorted(set(days)) or self.event not in days:
            raise ValueError("Use unique ascending dates including the event")
        pos = days.index(self.event)
        if min(pos, len(days) - 1 - pos) < self.window:
            raise ValueError("Insufficient history on both sides")
        return self


def change(a, b):
    return b / a - 1


def period(rows):
    returns = [change(a.value, b.value) for a, b in zip(rows, rows[1:])]
    movement = change(rows[0].value, rows[-1].value)
    benchmark = change(rows[0].benchmark, rows[-1].benchmark)
    return dict(
        movement=movement,
        benchmark=benchmark,
        excess=movement - benchmark,
        volatility=pstdev(returns),
        n=len(returns),
    )


def backtest(values, w):
    alpha = 2 / (w + 1)
    ew = values[0]
    errors = {k: [] for k in ("last", "mean", "ewma")}
    for i, v in enumerate(values):
        if i >= w:
            for k, p in [
                ("last", values[i - 1]),
                ("mean", mean(values[i - w : i])),
                ("ewma", ew),
            ]:
                errors[k].append(abs(v - p))
        ew = alpha * v + (1 - alpha) * ew
    return dict(
        n=len(errors["last"]),
        mae={k: mean(e) if e else None for k, e in errors.items()},
        next_ewma=ew,
    )


def analyze(study):
    rows = study.observations
    w = study.window
    i = next(j for j, r in enumerate(rows) if r.day == study.event)
    values = [r.value for r in rows[: i + 1]]
    changes = [change(a, b) for a, b in zip(values, values[1:])]
    history = changes[:-1]
    sigma = pstdev(history)
    out = {
        "pre": period(rows[i - w : i + 1]),
        "post": period(rows[i : i + w + 1]),
        "prior_positive_fraction": sum(v > 0 for v in history) / len(history),
        "prior_n": len(history),
        "validation": backtest(values, w),
        "event_z": (changes[-1] - mean(history)) / sigma if sigma > 1e-10 else None,
        "simulation": None,
        "label": "Exploratory, uncalibrated. Association does not establish causation.",
    }
    if len(history) >= 30:
        rng = Random(42)
        paths = []
        for _ in range(1000):
            price = values[-1]
            for r in rng.choices(history, k=w):
                price *= 1 + r
            paths.append(price)
        paths.sort()
        out["simulation"] = {
            "bootstrap_p10": paths[99],
            "p50": paths[499],
            "p90": paths[899],
            "steps": w,
        }
    return out
