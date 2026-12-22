# Theme trading: handoff from the stock-research chat (22-Dec-2026)

## Why this exists
- **The investor's point:** in today's market, stocks react as soon as people sense a theme, well before it shows in results. Waiting for the numbers means paying full price.
  - Example: Nelcast rose about 38% in three weeks (Rs.161 on 4-Dec to Rs.222 on 22-Dec-2026) on the Europe+1 story.
  - The deep dive found that Europe is still "not a very large percentage" of its business; the export jump is mainly the US.
- **What he wants:** to trade these theme moves and know when to exit, alongside long-term research.

## Agreed ideas to build on
1. **Pay for the base, get the theme free.**
   - For every theme stock, show a base value: today's business without the theme, at the stock's own normal (e.g. 3-year median) multiple.
   - Also show a "theme works" value.
   - Price at or below base: the theme is a free option, so early entry is fine. Price above base: the theme is being paid for.
   - Nelcast: base about Rs.226 (24.6x own median on FY29E EPS Rs.9.20, `research/Nelcast/`). At Rs.161 the theme was free; at Rs.222 it is paid for.
2. **Keep theme evidence and company evidence apart.**
   - Theme evidence: visits, policy, the trade deal.
   - Company evidence: revenue that actually comes from the theme, by geography or segment.
   - Tag every theme stock with its theme-revenue share.
   - A theme pick that shows nothing in its own numbers within two quarters drops back to "watch".
3. **Trading rulebook (to write, then test).**
   - **Entry:** a real trigger (news, filing, policy, theme-word jump) plus price confirmation (breakout on rising volume).
   - **Size:** a fixed risk per trade (e.g. 0.5-1% of the portfolio); position size = risk amount ÷ distance to the stop.
   - **Exits, set on day one:**
     - a stop-loss (fixed % or a close below a short moving average);
     - a time stop (nothing in 3-4 weeks means out);
     - trim above base value and above the "theme works" value;
     - euphoria exits: exchange price/volume queries, 30%+ in weeks, volume several times normal, upper circuits, promoter or large-holder selling;
     - a trailing stop once in profit.
   - **Risks to respect:**
     - small-cap liquidity and lower circuits (you may not be able to sell at the stop);
     - short-term capital gains tax of 20% plus costs;
     - keep trading and investing books separate: a stopped trade never becomes an investment.
4. **Backtest before real money.**
   - Test the rules on past theme runs: transformers, defence, rail, EMS, data centres, Europe+1.
   - Measure: how often the rules caught the move, the average gain and loss, how much was given back, and slippage in illiquid names.
   - Use the StockScans price history and technicals tools, or Screener's chart API.
5. **Wire it into the radar and the daily letters.**
   - For each theme stock, show price vs base value vs "theme works" value, plus euphoria signals.
   - Flag each one as *entry setup / hold / trim / exit*.
   - Base and theme values come from the deep-dive models in `research/<Company>/` (same repo).

## Ground rules
- **Stress-test; don't agree by default.** Plain language, Rs., no em-dashes, sources and dates on every fact.
- **The investor decides final rules and position sizes.** Propose, test, then discuss.
