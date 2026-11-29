# Model restructure (investor's request, 29-Nov-2026)

The investor reads the models line by line. His requests:

1. **The Drivers sheet is confusing.** He can't see the actual FY26 numbers (realisation and so on) next to the forecasts, so he can't tell where the forecast comes from.
2. **Split the drivers into 3 tabs, one per scenario**, so each tab is short and easy to read.
3. **No discount on the multiple.** Use the plain peer average. He will finalise the multiple himself.
4. **Build a valuation matrix** in the style of his JSW Energy example (layout below).
5. **Value every business on FY29.**

**Do NOT edit the note.** He will finalise the model first, and the note is updated afterwards. Save every script in `<company folder>/scripts/`. Do NOT git commit.

## A. Three scenario tabs: Drivers_Bear, Drivers_Base, Drivers_Bull
Put them right after the engine sheet, in this order.

**Top of each tab:**
- A title.
- 2-4 plain sentences on what this scenario assumes and why.
- A line saying "Change inputs here. The engine sheet 'Drivers' picks this tab when the selector = n."

**Columns:** Driver | Unit | FY24A | FY25A | FY26A | latest half-year or quarter actual where useful (e.g. 1HFY27A) | FY27E | FY28E | FY29E | FY30E | Basis / source.
- For December year-end companies, use the company's own year labels and say so.

**Rows:** grouped in the engine's own sections (capacity and volume, price or realisation per unit, costs, other income, capex and depreciation, financing and tax, working capital), in the same order as the engine.

**Inputs:**
- A driver that differs between scenarios is a **blue input** on its own tab.
- A driver common to all scenarios is a blue input on Drivers_Base only. On Drivers_Bear and Drivers_Bull it is a green link to Drivers_Base, so it is changed in one place.

**Historical columns:**
- Show the actual value of the SAME driver: realisation per unit, utilisation, material % of sales, employee cost per unit, margins, working-capital days, capex, and so on.
- Use formulas linked to the history on P&L / Segments / Quarterly (green) wherever possible. Otherwise use blue inputs with a source.
- The investor must be able to read across a row from FY24A to FY30E and see the trend.

**Bottom of each tab, "What this scenario produces":**
- FY24A-FY30E revenue, growth, EBITDA, EBITDA margin, PAT, EPS, BVPS, ROE, cash from operations and net debt.
- Paste these values from a run with that scenario selected (blue font, labelled "snapshot, run dd-mmm-yyyy").
- Add the FY29E target at the peer-average P/E.

## B. Engine sheet "Drivers"
**Do not rename it.** openpyxl does not update other sheets' formulas when a sheet is renamed.
- It stays the calculation sheet, with the selector.
- Each existing bear / base / bull input row in it becomes a green link to the matching cell on Drivers_Bear / Drivers_Base / Drivers_Bull. The LIVE rows keep their CHOOSE / INDEX formulas.
- Group and hide those sub-rows (outline level 1, hidden), so the sheet shows only live values.
- Common inputs on Drivers become links to Drivers_Base.
- Put this note at the top: "Inputs live on Drivers_Bear / Drivers_Base / Drivers_Bull. This sheet only calculates. Scenario selector: <cell>."
- If the model has a 4th scenario (floor), make a Drivers_Floor tab the same way.

**After rewiring, prove nothing changed.** Every scenario must give exactly the same results as before (compare against a saved copy) before you make the valuation changes in C and D.

## C. Valuation basis
**Multiple:**
- The plain average trailing P/E of the named listed peers, with NO discount (size, SME, concentration or anything else).
- Peers are those named in the offer document's "Basis for issue price", plus any peers already used in the model.
- Take the latest trailing P/E for each peer from Screener (`https://www.screener.in/company/<code>/`), with the date.
- List each peer with its P/E and source. Show the average, and the median as a memo.
- Use the same multiple in bear, base and bull. Do the same for EV/EBITDA and P/BV, using the peers' latest values where Screener gives them (otherwise mark "to be checked on Bloomberg").

**Valuation year:**
- FY29E for March year-end companies.
- For a December year-end company, use the year ending Dec-2028 (the closest equivalent to FY29 for March-year companies). Label it clearly and explain it in one line.
- Net debt for EV comes from the previous year end.

## D. New sheet "Valuation_Matrix" (copy the investor's layout)
**Top block:** CMP (with date) | No. of shares (crore) | Market cap (Rs crore).

**Header row:** years FY24 … FY30E (actuals then estimates).

**Block 1, P/E methodology:**
- Row "EPS (Rs./share)".
- Row "At CMP of Rs.x / share: implied P/E".
- Rows "Target price @ Lx P/E", "@ Mx P/E", "@ Hx P/E". M is the peer average (rounded to a whole number); L and H are about 25% below and above, rounded.
- Every year gets a value.

**Block 2, EV/EBITDA methodology:**
- Row "EBITDA (Rs. crore)".
- Row "implied EV/EBITDA" at CMP: EV = market cap + net debt at that year end.
- Three target rows. Target per share = (multiple × EBITDA − net debt at the previous year end) / shares.

**Block 3, P/BV methodology:**
- Row "BVPS".
- Row "implied P/BV".
- Three target rows.

**Highlight in yellow** the FY29E cell at the peer-average multiple in each block, as in his image.

**Live formulas:**
- All formulas are live off the current scenario.
- Put a line at the top: "Scenario shown: <live label from the selector>".
- Format: Arial, a dark blue (navy) header bar, numbers to 0 dp for prices and 1 dp for multiples.

**Below the matrix:**
- A pasted scenario table: floor (memo), bear, base and bull, each showing FY29E EPS, target at the peer-average P/E, and upside vs CMP.
- Chance of management's plan already in the price = (CMP − base) / (bull − base).
- The rating on base (BUY above +15%, HOLD -5% to +15%, SELL below -5%), and the distance to the nearest rating line.

## E. Existing Valuations sheet
- Point its primary method to FY29E at the peer-average P/E, or replace its summary with links to Valuation_Matrix.
- Re-paste every pasted scenario table and the floor memo at the new basis.
- Keep its checks working (live target = pasted target for the live scenario).

## F. Checks and records
- Recalculate with `python3 /root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py <file> 60`. There must be 0 errors.
- Run every scenario. Every check row must be about 0. Set the selector back to base.
- Save the model in place, as the same file name. Git keeps the old version.
- Add a dated entry to notes/status.md: what was restructured; the peers and multiples used (with date); the new targets (floor / bear / base / bull on FY29E); the rating; and the chance in the price.

## Final reply (under 250 words)
- The new sheets.
- Proof that the restructure did not change any result.
- The peer list with multiples, and the average used.
- FY29E EPS and targets for floor / bear / base / bull, the rating, and the chance in the price.
- The check results under all scenarios.
