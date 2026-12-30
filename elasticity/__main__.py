"""python -m elasticity [--subscriptions PATH] [--prices PATH] [--json]

Prints the elasticity of every price change in the price list."""
from __future__ import annotations

import argparse
import json

from .data import load_price_list, load_subscriptions
from .estimate import estimate
from .events import price_events


def run(subscriptions=None, prices=None) -> list[dict]:
    df = load_subscriptions(subscriptions)
    return [estimate(df, e) for e in price_events(load_price_list(prices))]


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m elasticity")
    ap.add_argument("--subscriptions")
    ap.add_argument("--prices")
    ap.add_argument("--json", action="store_true", help="print the full results as JSON")
    a = ap.parse_args()
    results = run(a.subscriptions, a.prices)
    if a.json:
        print(json.dumps(results, indent=2, default=float))
        return
    print(f"{'price change':<44} {'elasticity':>10} {'early':>7} {'late':>7}  {'steady':<6} {'placebo':>8}  pass")
    for r in results:
        print(f"{r['event']:<44} {r['elasticity']:>10.2f} {r['elasticity_early']:>7.2f} "
              f"{r['elasticity_late']:>7.2f}  {'yes' if r['steady'] else 'no':<6} "
              f"{r['placebo_elasticity']:>8.2f}  {'yes' if r['placebo_pass'] else 'no'}")


if __name__ == "__main__":
    main()
