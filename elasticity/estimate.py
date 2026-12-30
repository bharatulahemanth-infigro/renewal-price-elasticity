"""The price elasticity of renewal for one price change.

Method (difference in differences on log renewal rates):

  treated   the product whose price changed (e.g. Telugu Quarterly)
  control   the same pack in the other language, whose price did not change in the window
  before    expiries in the `window_months` before the change date
  after     expiries in the `window_months` from the change date

  log_did    = (log r_treated_after - log r_treated_before) - (log r_control_after - log r_control_before)
  elasticity = log_did / log(price_after / price_before)

Every rate is read at the treated group's habit mix before the change (matching.py), so a change in who is
expiring is not mistaken for a change in how likely they are to renew.

An elasticity of -0.5 means a 10% price rise lowers the renewal rate by about 5%.
"""
from __future__ import annotations

import math

import pandas as pd

from .events import PriceEvent
from .matching import habit_mix, reweighted_rate

LANGUAGES = ("Telugu", "Tamil")
# A placebo passes when its elasticity is within this distance of zero.
PLACEBO_TOLERANCE = 0.25


def control_language(language: str) -> str:
    return next(l for l in LANGUAGES if l != language)


def windows(df: pd.DataFrame, event: PriceEvent, change_date: pd.Timestamp | None = None) -> dict[str, pd.DataFrame]:
    """The four cells of the comparison, by expiry date. `change_date` defaults to the event's own date."""
    change = pd.Timestamp(change_date if change_date is not None else event.change_date)
    start = change - pd.DateOffset(months=event.window_months)
    end = change + pd.DateOffset(months=event.window_months)
    same_pack = df[df["pack"] == event.pack]
    treated = same_pack[same_pack["language"] == event.language]
    control = same_pack[same_pack["language"] == control_language(event.language)]

    def cut(frame, lo, hi):
        return frame[(frame["expiry_date"] >= lo) & (frame["expiry_date"] < hi)]

    return {
        "treated_before": cut(treated, start, change),
        "treated_after": cut(treated, change, end),
        "control_before": cut(control, start, change),
        "control_after": cut(control, change, end),
    }


def log_did(cells: dict[str, pd.DataFrame]) -> tuple[float, dict[str, float]]:
    """(log difference in differences, the four reweighted rates)."""
    reference = habit_mix(cells["treated_before"])
    rates = {
        "treated_before": reweighted_rate(cells["treated_before"], reference),
        "treated_after": reweighted_rate(cells["treated_after"], habit_mix(cells["treated_after"])),
        "control_before": reweighted_rate(cells["control_before"], reference),
        "control_after": reweighted_rate(cells["control_after"], reference),
    }
    if any(not r > 0 for r in rates.values()):
        return float("nan"), rates
    did = (math.log(rates["treated_after"]) - math.log(rates["treated_before"])) - (
        math.log(rates["control_after"]) - math.log(rates["control_before"]))
    return did, rates


def estimate(df: pd.DataFrame, event: PriceEvent) -> dict:
    """The elasticity for one price change, with the numbers behind it and the steadiness check."""
    cells = windows(df, event)
    did, rates = log_did(cells)
    price_move = math.log(event.price_after / event.price_before)
    elasticity = did / price_move if price_move else float("nan")
    early, late = halves(df, event)
    placebo_elasticity, placebo_pass = placebo(df, event)
    return {
        "event": event.name,
        "language": event.language,
        "pack": event.pack,
        "change_date": f"{event.change_date:%Y-%m-%d}",
        "price_before": event.price_before,
        "price_after": event.price_after,
        "expiries": {k: int(len(v)) for k, v in cells.items()},
        "rates": rates,
        "log_did": did,
        "elasticity": elasticity,
        "elasticity_early": early,
        "elasticity_late": late,
        "steady": steady(early, late),
        "placebo_elasticity": placebo_elasticity,
        "placebo_pass": placebo_pass,
    }


def halves(df: pd.DataFrame, event: PriceEvent) -> tuple[float, float]:
    """The elasticity read on the first and on the second half of the after window (same before window)."""
    cells = windows(df, event)
    after = cells["treated_after"], cells["control_after"]
    mid = event.change_date + pd.DateOffset(months=event.window_months // 2)
    out = []
    for keep in (lambda f: f[f["expiry_date"] < mid], lambda f: f[f["expiry_date"] >= mid]):
        part = dict(cells, treated_after=keep(after[0]), control_after=keep(after[1]))
        did, _ = log_did(part)
        out.append(did / math.log(event.price_after / event.price_before))
    return out[0], out[1]


def placebo(df: pd.DataFrame, event: PriceEvent) -> tuple[float, bool]:
    """The elasticity a fake change one window early would show, and whether it is within the tolerance.
      
    Read exactly like the real change; a placebo that cannot be read (NaN) does not pass."""
    placebo_date = event.change_date - pd.DateOffset(months=event.window_months)
    did, _ = log_did(windows(df, event, placebo_date))
    price_move = math.log(event.price_after / event.price_before)
    elasticity = did / price_move if price_move else float("nan")
    return elasticity, not math.isnan(elasticity) and abs(elasticity) <= PLACEBO_TOLERANCE


def steady(early: float, late: float) -> bool:
    """Both halves readable and pointing the same way."""
    if any(math.isnan(x) for x in (early, late)):
        return False
    return (early > 0) == (late > 0)
