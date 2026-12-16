# Prompt for Claude for Excel: fixes to JSW Infra_2.xlsx (latest model, SOTP Rs 372)

Copy everything below the line into Claude for Excel with **JSW Infra_2.xlsx** open.

---

You are editing my equity research model **JSW Infra_2.xlsx**. Follow my existing conventions: blue font for hard-coded inputs, black for formulas, green for cross-sheet links. Do not overwrite any formula unless a step below says so. Before changing anything, show me the current value of each cell you will touch. After each step, show the before and after values of SOTP!N49 (SOTP value per share) and Valuation!J34 (TP).

## Step 1: make Keni's ramp-up one source of truth (main fix)

The model has two Keni volume ramps that disagree for the same year:
- **SOTP!E38** values Keni on FY33E EBITDA = `Assumptions!H1634 * SOTP!C9 * Assumptions!R1175 * (1+Assumptions!R1176) * Assumptions!R333`. With SOTP!C9 = 55% utilisation, that gives **Rs 6,564 mn**.
- **The Keni sheet DCF block** (rows 301–322) ramps volume from the FY32E stub. Keni!U304 = 1.5 MT for 91 days (DCF!I82); Keni!V304 = `MIN(U304*365/DCF!$I$82*(1+$O$305), V308)` annualises it to ~6 MT and grows it at Keni!O305 (7.3%). That gives FY33E utilisation of **22%** and EBITDA of **Rs 2,593 mn** (Keni!V312). Utilisation stays below 35% to FY40E.

Do the following:
1. On the Keni sheet, next to the DCF block, add an input row "Keni utilisation ramp, %" for FY32E–FY40E. Use blue font with these placeholder values: FY32E stub as now, FY33E 55%, FY34E 60%, FY35E 65%, FY36E 70%, then 75% flat. **Stop and ask me to confirm or change these values before continuing.**
2. Repoint Keni!V304 onwards (volumes) to capacity × the ramp row × share of year, still capped by row 308.
3. Repoint SOTP!C9 so that it reads the FY33E value of the new ramp row instead of a hard-coded 55%, so the two cannot drift apart.
4. Check whether any Assumptions rows for Keni (around rows 17, 101, 221, 279, 1634) use their own utilisation. If they do, list them and ask me before linking them to the ramp.
5. Report Keni FY33E EBITDA, SOTP!M38, SOTP!N38, Keni's DCF EV and SOTP!N49 before and after.

## Step 2: fix the labels in the SOTP sheet (no change to value)
1. Column O methodology text must match column H (years discounted):
   - SOTP!O34:O37 say "disc. 1 yr" but H = 2. Change them to "disc. 2 yrs".
   - SOTP!O38 says "disc. 4 yrs" but H = 5. Change it to "disc. 5 yrs".
   - Better: build each label with a formula from D, F and H, e.g. `="EV/EBITDA "&F34&"x on "&D34&", disc. "&H34&" yrs"`.
2. The note in SOTP!B55 says "one EV/EBITDA multiple for all assets (C7)". That is no longer true: Ennore Bulk, Mangalore Container, PNP and Ramayapatnam are at 12x, and Keni and Logistics at 15x. Rewrite the note to say the default is 18x (C7), with lower multiples for the assets listed, and give the reason in one phrase (lower ROCE / concession assets). Leave the multiples themselves unchanged.
3. Rename header P11 to "ROCE (post-tax)". Every source cell (row 222 on the operating-asset sheets and row 326 on the project sheets) is EBIT × (1 − tax) / capital employed.

## Step 3: report only, change nothing
List each of the following with the cells involved and the value impact if fixed:
1. **Multiples vs ROCE.** Oman (ROCE 4%), Murbe (1%), Kolkata CT-2 (1%), Paradip East Quay Coal (7%) and Standalone (8%) stay at 18x, while PNP (7%) and Mangalore Container (6%) are at 12x. What would SOTP!N49 be if every asset with ROCE below 8% were at 12x?
2. **No IDC on Ramayapatnam.** Interest (Ramayapatnam row 237) is zero before COD, while debt is drawn from FY27E (row 233: 6.0 / 27.5 / 59.2 bn). Estimate the interest during construction at the row 262 rate and its impact on gross block, depreciation and TP if capitalised.
3. **Ramayapatnam premium timing.** The first Rs 7,500 mn (Ramayapatnam!P220) is in FY27E, which assumes all conditions precedent are met by 31-Mar-27. Show the impact on FY27E–FY28E net debt and on the TP if it moves to FY28E.
4. **Ramayapatnam capacity.** It stays at 34 MTPA in the main sheet (row 207) to FY32E, while the DCF block (row 306) jumps to 68 MTPA in FY33E with Phase II. Confirm that the Phase II capex (rows 239–242, N242 = 25,000) and capacity are treated consistently in both blocks.

5. **Ramayapatnam ROCE definition.** Ramayapatnam!S280:U280 (and S277:U277) divide EBIT by total assets (row 117). Total assets include the growing cash balance (row 105), the GST input credit (row 107) and Phase II work in progress from FY31E, so ROCE shows only 3.0–3.8%. Add a row for ROCE on the Phase I project cost (EBIT / Ramayapatnam!S228, the Rs 67 bn gross block), pre-tax and post-tax at N213. That gives 3.2% / 4.1% / 5.1% pre-tax for FY30–32E, matching the deck.

Do not change the CMP (Valuation!C2 = 320.5) or the TP multiple. Summarise all changes at the end in a table with cell, old value, new value and reason.
