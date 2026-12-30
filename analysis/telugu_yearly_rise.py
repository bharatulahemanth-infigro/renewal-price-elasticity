"""Telugu Yearly price rise (399 -> 699 on 2025-06-01): what happened to renewal and revenue.

Run from the repository root:  python -m analysis.telugu_yearly_rise
"""
import pandas as pd

from elasticity.data import load_price_list, load_subscriptions
from elasticity.estimate import estimate
from elasticity.events import price_events


def window(df, event, language, after):
    """Expiries of the event's pack in one language, in the window before or after the change."""
    offset = pd.DateOffset(months=event.window_months)
    lo, hi = (event.change_date, event.change_date + offset) if after else (event.change_date - offset, event.change_date)
    rows = df[(df["language"] == language) & (df["pack"] == event.pack)]
    return rows[(rows["expiry_date"] >= lo) & (rows["expiry_date"] < hi)]


def summary(frame):
    """Shares of expiring users, and revenue per expiring user."""
    same_pack = frame["renewal_pack"] == frame["pack"]
    return {
        "renewed any pack": frame["renewed"].mean(),
        "renewed the same pack": same_pack.mean(),
        "moved to a cheaper pack": ((frame["renewed"] == 1) & ~same_pack).mean(),
        "revenue per expiring user": frame["amount_paid"].fillna(0).mean(),
    }


def main():
    df = load_subscriptions()
    event = next(e for e in price_events(load_price_list()) if (e.language, e.pack) == ("Telugu", "Yearly"))
    for language in ("Telugu", "Tamil"):
        print(language, event.pack, "(price rise)" if language == event.language else "(control)")
        for label, after in (("before", False), ("after", True)):
            print(f"  {label}:", {k: round(float(v), 4) for k, v in summary(window(df, event, language, after)).items()})

    # the toolkit counts any renewal; here a renewal only counts if the user bought the same pack again
    same_pack = df.assign(renewed=(df["renewal_pack"] == df["pack"]).astype(int))
    for label, data in (("any renewal", df), ("same pack", same_pack)):
        r = estimate(data, event)
        print(f"elasticity ({label}): {r['elasticity']:.2f}  early {r['elasticity_early']:.2f}  "
              f"late {r['elasticity_late']:.2f}")


if __name__ == "__main__":
    main()
