# Daily scan for reason-based ideas (TRIAL)

**Not in use (22-Dec-2026): the user does not want a daily list. Kept as the scoring reference; the history test in REASON_TEST_SPEC.md comes first.**

**After the first history test (REASON_TEST_RESULTS.md):** an order win alone is not a trade reason, and the Size points below are not supported. Do not list a name on an order win or a routine US drug approval only.

Started 22-Dec-2026. Purpose: catch stocks that move, or should move, on a reason (order, approval, deal, policy, theme news) before results show it.
Status: a trial list. The scores and cut-offs below are judgement, not proven. They change only when the look-back by reason type or the log gives evidence, never to make one past winner fit.
Skip the letter section if the user has asked to hold it.

## Output
One block in the daily letter inside "2. New on radar", headed **Reason-based ideas (trial)**. At most 5 names, none if nothing holds up. About half a page. For each name:
- what happened and the date; the score; price now and the move since the day before the news
- a level to act above, a level to leave below
- what could make it wrong; one or two questions for management
- who could move next (peers or suppliers with the same driver that have not moved)

Add one line for the names dropped and why, and one line on how earlier trial ideas are doing, losers included. Always call it a trial. No position sizes.

## Step 1. Collect the day's reasons
1. `searchDocuments`, sort newest, dateFrom = last trading day, limit 30, docType in turn: "Orders / Contracts" (query "order"), "Press Release" (query "approval", then "launch"), "M&A / Restructuring" (query "acquisition"). Use 1 to 2 word queries. Maximum 10 calls a minute.
2. `getNews` with no company filter, today, limit 30, plus the policy and global items already found by the letter's own scans.

## Step 2. Collect the day's movers
`screenStocks` on today's data. A stock enters by ANY of these doors:
- **A. One-day move:** `Returns 1D` >= 4, `Market Capitalization` > 500, and `Volume` >= 2.5 x `Volume SMA 20D` OR >= 2.5 x `Volume SMA 50D`. Run it as two screens and join them. (The 50-day test alone missed eMudhra on 2-Dec-2026; its volume that day was 7.7 times the 20-day average.)
- **B. One-week build:** `Returns 1W` >= 8 and `Volume SMA 5D` >= 2 x `Volume SMA 50D`, same size limit.
- **C. Strong reason, no volume needed:** any filing from step 1 that scores 7 or more in step 3.
- **D. Theme event:** when a policy, regulator or global event hits a theme, list every listed company with 25% or more of sales in it, whatever its price or volume did.

Do not use `Traded Value 1D` on past dates: it returns no matches.

## Step 3. Match and score the reason (0 to 10)
Open the filing itself. Do not score from a headline.

| Test | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| **New?** Date it was FIRST published | over 3 trading days ago | 1 to 3 trading days ago | since the last close | |
| **Size:** value per year of the contract against last 12 months' sales | under 5% | 5 to 15% | 15 to 30% | over 30% |
| **Speed:** when it reaches profit | over 2 years, or not known | 1 to 2 years | within 12 months | |
| **Firm?** | plan, MoU, target, broker upgrade | lowest bidder, term sheet, official report or warning | letter of intent after a won tender, signed deal awaiting approval, official draft rule | signed contract, final approval, rule or treaty in force |

- For a multi-year contract, divide by the years. If the period is not given, assume 2 years and say so.
- For policy and theme events, use the share of today's sales exposed to it: under 10% = 0, 10 to 25% = 1, 25 to 50% = 2, over 50% = 3.
- **No reason, New = 0 or Firm = 0: not an idea.** Log it as dropped. (SJVN rose about 20% on 22-Dec-2026 on a project it had announced on 23-Nov.)
- Size = 0: tag **Story** and log it, but do not list it.
- 6 or more: can be listed. 5 or less: log only.

## Step 4. Checks that can still remove a name
- **Run so far:** up over 40% in a month = late, log only.
- **Can it be traded:** average daily value (`Traded Value SMA 20D`) under Rs. 1 crore = too thin, log only. Under Rs. 5 crore = say so in the letter.
- **Promoter and insider selling:** `getOwnershipActivity`, last 90 days. State any sale with its price.
- **Funding:** a fresh share issue at a lower price, high debt or weak cash flow goes in "what could make it wrong".
- **SME or governance flags:** state them.

## Step 5. Levels
- Not moved yet: act only on a close above the 20-day average price; leave on a close below the 20-day low.
- Already moved: leave on a close below the last close before the news. If that is more than 12% away, write "wait" and give the level at which to look again.
- These are watch levels for the user to judge, not buy orders.

## Step 6. Log everything
File: `ideas_log.json`. Log listed ideas AND dropped ones, so we can see whether the reason check adds anything.
- `flag_price`: the price when flagged. `entry_price`: the NEXT trading day's close, because the letter goes out after the market shuts. Fill it in the next run.
- Fill `ret_1d`, `ret_5d`, `ret_20d` (trading days, from `entry_price`) and the Nifty Smallcap 250 over the same days as each falls due. Use Nifty 50 for large caps.
- Never delete or reword an old entry. Corrections go in `note`.
- `daily_counts`: how many stocks passed each door, so the false-alarm rate is visible.
- `user_view`: the user's yes or no and their reason, whenever they give one.
- Review after 20 listed ideas or 3 months, whichever is later. Before that, do not claim the list works.

## Timing
Evening run with the daily letter. Prices are live in market hours, and on 22-Dec-2026 a filing signed at 1:20 PM could be searched by about 2:20 PM, so a midday scan is possible. It is not set up.
