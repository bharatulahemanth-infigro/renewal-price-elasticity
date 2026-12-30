# renewal-price-elasticity

How much does a price change move renewals? This small toolkit estimates the **price elasticity of renewal**
for a subscription video app: when the price of a pack changes, how does the share of expiring subscribers who
renew change?

The data is **synthetic**: an imaginary streaming app with two languages (Telugu, Tamil) and three packs
(Monthly, Quarterly, Yearly), January 2024 to December 2025.

## Quick start

Python 3.10 or later, with pandas and numpy:

```bash
pip install -r requirements.txt
python -m elasticity          # the elasticity of every price change in data/price_list.csv
python -m elasticity --json   # the same, with every number behind it
python -m unittest            # the tests
```

## The data

`data/subscriptions.csv.gz` has one row per subscription that **expired** (633,600 rows):

| column | meaning |
|---|---|
| `user_id` | the subscriber |
| `language`, `pack` | the product that expired: Telugu or Tamil; Monthly, Quarterly or Yearly |
| `purchase_date`, `expiry_date` | when the expiring pack was bought and when it ran out |
| `habit` | how many times the user renewed in the 24 months before this expiry: `0`, `1`, `2-3`, `4+` |
| `renewed` | 1 if the user bought again within 30 days of the expiry |
| `renewal_date`, `renewal_pack`, `amount_paid` | the renewal, if there was one (the pack bought may differ from the one that expired) |

`data/price_list.csv` has the list price of each product and the date each price took effect.

## The method

For one price change (say Telugu Quarterly, ₹199 → ₹149 on 1 March 2025):

- **treated**: expiries of the product whose price changed;
- **control**: the same pack in the other language, whose price did not change;
- **before / after**: expiries in the months before and after the change (4 months, 6 for Yearly).

```
log_did    = (log r_treated_after − log r_treated_before) − (log r_control_after − log r_control_before)
elasticity = log_did / log(price_after / price_before)
```

The control takes out what moved for everyone (seasons, a market trend). Each renewal rate is read at the same
**habit mix**, because a habitual renewer is far more likely to renew than a first-timer: if a price cut brings
in many first-time buyers, the raw renewal rate falls even when each kind of user renews more. See
`elasticity/matching.py`.

A result is marked **steady** when the first and second halves of the after window point the same way.

A **placebo** check guards against a quiet failure of the method. The estimate is read again on a fake change
one window before the real one, when no price moved, with the same cells and the same habit mix. If the treated
product and its control were already drifting apart, the fake change shows an effect, and the real elasticity
cannot be trusted. The fake result is divided by `log(price_after / price_before)` so it reads as an
elasticity; the placebo **passes** when it is within ±0.25. A placebo that cannot be read (for example, no data
that far back) does not pass. The result has `placebo_elasticity` and `placebo_pass`, and the table shows both.

An elasticity of **−0.5** means a 10% price rise lowers the renewal rate by about 5%.

## Layout

```
elasticity/
  data.py        loading the two files
  events.py      price changes from the price list; window lengths
  matching.py    renewal rates at a common habit mix
  estimate.py    the four cells, the log difference in differences, the elasticity, the steady check
  __main__.py    the command line
tests/           unittest tests
data/            the synthetic data
docs/issues/     open issues
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Open issues are in [docs/issues/](docs/issues/).

## Licence

MIT, see [LICENSE](LICENSE).
