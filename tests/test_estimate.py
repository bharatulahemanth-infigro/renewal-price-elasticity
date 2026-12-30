import math
import unittest

import numpy as np
import pandas as pd

from elasticity.estimate import estimate, windows
from elasticity.events import PriceEvent, price_events

CHANGE = pd.Timestamp("2025-03-01")
DRIFT_START = pd.Timestamp("2024-11-01")


def synthetic(n_per_month=4000, effect=0.0, seed=1, drift=0.0):
    """Two languages, one pack, renewal 50% everywhere; the treated product's rate is multiplied by
    (1 + drift) from DRIFT_START, before the change, and by (1 + effect) from the change date.
    The habit mix never changes."""
    rng = np.random.default_rng(seed)
    rows = []
    for language in ("Telugu", "Tamil"):
        for month in pd.period_range("2024-09", "2025-08", freq="M"):
            start = month.to_timestamp()
            expiry = start + pd.to_timedelta(rng.integers(0, month.days_in_month, n_per_month), unit="D")
            habit = rng.choice(["0", "1", "2-3", "4+"], n_per_month)
            rate = 0.5
            if language == "Telugu":
                if start >= DRIFT_START:
                    rate *= 1 + drift
                if start >= CHANGE:
                    rate *= 1 + effect
            rows.append(pd.DataFrame({"language": language, "pack": "Quarterly", "expiry_date": expiry,
                                      "habit": habit, "renewed": (rng.random(n_per_month) < rate).astype(int)}))
    return pd.concat(rows, ignore_index=True)


EVENT = PriceEvent("Telugu", "Quarterly", CHANGE, 199.0, 149.0)


class Windows(unittest.TestCase):
    def test_cells_split_on_expiry_date(self):
        cells = windows(synthetic(n_per_month=200), EVENT)
        self.assertTrue((cells["treated_before"]["expiry_date"] < CHANGE).all())
        self.assertTrue((cells["treated_after"]["expiry_date"] >= CHANGE).all())
        self.assertTrue((cells["control_after"]["language"] == "Tamil").all())
        self.assertEqual(cells["treated_before"]["expiry_date"].min(), pd.Timestamp("2024-11-01"))


class Estimate(unittest.TestCase):
    def test_no_effect_gives_an_elasticity_near_zero(self):
        result = estimate(synthetic(effect=0.0), EVENT)
        self.assertLess(abs(result["elasticity"]), 0.15)

    def test_planted_effect_is_recovered(self):
        # a 25% price cut that lifts renewal by 20%: elasticity = log(1.2) / log(149 / 199)
        truth = math.log(1.2) / math.log(149 / 199)
        result = estimate(synthetic(effect=0.2), EVENT)
        self.assertAlmostEqual(result["elasticity"], truth, delta=0.15)
        self.assertTrue(result["steady"])


class Placebo(unittest.TestCase):
    def test_no_drift_passes_the_placebo(self):
        result = estimate(synthetic(effect=0.0), EVENT)
        self.assertTrue(result["placebo_pass"])
        self.assertLess(abs(result["placebo_elasticity"]), 0.25)

    def test_a_drift_before_the_change_fails_the_placebo(self):
        result = estimate(synthetic(drift=0.2), EVENT)
        self.assertFalse(result["placebo_pass"])
        self.assertGreater(abs(result["placebo_elasticity"]), 0.25)

    def test_a_placebo_with_no_data_that_far_back_does_not_pass(self):
        df = synthetic()
        df = df[df["expiry_date"] >= pd.Timestamp("2024-11-01")]  # nothing left in the fake before window
        result = estimate(df, EVENT)
        self.assertFalse(result["placebo_pass"])
        self.assertTrue(math.isnan(result["placebo_elasticity"]))


class PriceEvents(unittest.TestCase):
    def test_a_price_change_is_an_event_and_an_unchanged_row_is_not(self):
        prices = pd.DataFrame({
            "language": ["Telugu"] * 3, "pack": ["Quarterly"] * 3,
            "valid_from": pd.to_datetime(["2023-01-01", "2024-01-01", "2025-03-01"]),
            "price": [199, 199, 149]})
        events = price_events(prices)
        self.assertEqual(len(events), 1)
        self.assertEqual((events[0].price_before, events[0].price_after), (199.0, 149.0))


if __name__ == "__main__":
    unittest.main()
