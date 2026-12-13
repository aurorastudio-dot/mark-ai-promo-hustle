# Step 7: Count your profit

`07_profit/ledger.csv`:
```
date,type,business,item,amount,currency,amount_usd,note
```
`type` is one of: `payment` (pay-what-it's-worth), `upsell` (extra video or Shorts), `cost`.

Costs to log: Claude plan, Higgsfield plan and every top-up or upgrade, email or domain, anything else paid during the run. Convert to USD with the rate on the payment date and write the rate in `note`.

`07_profit/report.md`:
| Line | Value |
|---|---|
| Contacted | n (by channel) |
| Replies | n (yes / maybe / no / has-agency / remove-me / anti-AI) |
| Yes rate | % |
| Paid | n, average amount |
| Revenue | $ |
| Costs | $ (itemised) |
| Profit | $ |
| Pending | videos delivered, not yet paid |
| Late replies | yes after deadline |
| Referrals | n, from whom |
| Benchmark | Mark: 50 contacted, 4 yes (8%), 3 paid, $1,047 revenue, $389 cost, $658 profit |

End with three lines: what worked (niche, channel, format), what didn't, and what you (the boss) want done next run.
