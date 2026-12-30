# Telugu Yearly price rise (₹399 → ₹699, 1 June 2025)

Code: `python -m analysis.telugu_yearly_rise`. It reads the six months of expiries before and after the change
(the toolkit's window for Yearly). The control is Tamil Yearly, whose price did not change.

## Short answer

Yearly users did **not** barely react. The toolkit reports an elasticity near zero (-0.09) because it counts any
renewal as a renewal, and about 8 in 100 expiring Yearly users answered the rise by buying the cheaper Quarterly
pack instead. Counting only users who stayed on Yearly, the elasticity is about **-0.5**. Even so, revenue per
expiring user rose by about 40% against the control over these six months.

| Telugu Yearly, share of expiring users | Before | After |
| --- | ---: | ---: |
| Renewed any pack | 43.0% | 41.5% |
| Renewed Yearly | 43.0% | 33.1% |
| Moved to Quarterly | 0% | 8.4% |
| Left (renewed nothing) | 57.0% | 58.5% |
| Revenue per expiring user | ₹171.6 | ₹243.7 |

Tamil Yearly (control): renewed 43.2% → 44.1%; revenue per expiring user ₹172.2 → ₹175.8.

## 1. How much did the rise change renewal?

The toolkit's -0.09 measures "renewed any pack". On that measure, little changed (43.0% → 41.5%), which is
where "Yearly users barely reacted" came from. Measured as "bought Yearly again", the toolkit's own method (log
difference in differences against the control, at a fixed habit mix) gives an elasticity of **-0.50**: about 24%
fewer users stayed on Yearly than the control predicts for a 75% price rise. The two halves of the after window
agree on direction but not on size (-0.36 early, -0.66 late), so I would say "about -0.5, plausibly between
-0.35 and -0.65". This is a comparison with a control group, not an experiment.

## 2. What happened to users who did not renew Yearly?

The share staying on Yearly fell about 10 points (43.0% → 33.1%). About 8.4 points of that moved to Quarterly,
and about 1.5 points left altogether. Before the rise nobody moved from Yearly to Quarterly; the Tamil control
shows no such moves at all. So most of the lost Yearly buyers are still customers, on a cheaper pack.

## 3. Was the rise good for the business in these months?

Revenue per expiring Telugu Yearly user went from ₹171.6 to ₹243.7 (+42%); the control went from ₹172.2 to
₹175.8 (+2%). Relative to the control that is about +39%. Fewer users paid, but each Yearly user pays ₹300 more,
and the downgraders still pay for Quarterly. This covers six months after the rise only.

## 4. What this data cannot tell us

- **A full cycle.** A Yearly buyer decides once a year. The users who renewed at ₹699 have not yet faced the next
  renewal, when they could leave.
- **The downgraders' value.** We do not know whether they keep renewing Quarterly or leave after one quarter.
- **Other causes.** Telugu Quarterly was cut from ₹199 to ₹149 on 1 March 2025, three months before the Yearly
  rise. No one moved to Quarterly in those three months, which points at the Yearly rise, but a cheaper Quarterly
  next to a dearer Yearly may be what makes switching attractive. There was no randomised test.
- **Method details.** The elasticity comes from the current `log_did`, which pull request #4 corrects; values may
  shift slightly once it merges.

**Next measurements:** follow the downgraders for a year, check Yearly renewals at the next cycle, and test an
intermediate price (for example ₹549) on a random part of the users.

## 5. Recommendation

Keep the ₹699 price for now: revenue per expiring user is about 40% higher than the control, and most users who
left Yearly moved to Quarterly instead of leaving. Stop saying Yearly users barely reacted: about a quarter of
Yearly buyers did, and the price change is shifting customers to a cheaper pack. Review again once a full year of
renewals is in, and test a lower price on part of the users before deciding the price is right.
