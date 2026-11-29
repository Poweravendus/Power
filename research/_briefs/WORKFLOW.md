# How the investor wants each company done (agreed on Qualiance, 29-Nov-2026)

Follow these steps in order, one company at a time. Don't run ahead of the investor.

## 1. Brief
- Start with a short brief on the business: what it makes, who buys it, how it earns, history and recent results.

## 2. Assumptions, discussed one at a time in chat
- No scenarios: one case only.
- Order: capacity and volume, then price per unit, then costs and margin, then below EBITDA, then working capital and capex, then valuation.
- For each assumption:
  - show the history (FY24 to FY26 and the latest half-year);
  - show management's guidance;
  - show peers;
  - give a recommendation.
- Wait for the investor's decision before moving on. Stress-test his questions; don't just agree.
- Record each decision in `<company>/notes/assumptions_agreed.md`.
- Put anything only management can answer into the questions for management as you go.

## 3. Model: a simple single-case model in his JSW Energy format
**Sheets:** FinSumm, Assumptions, Financials, Qtrly (half-year or quarter), Valuation.

**Format:**
- Arial 9 on a grey F2F2F2 background.
- Labels in column B, unit in column C, years across, FY23 to FY30E.
- Inputs in blue; growth and margin rows in italic red; totals in bold.
- Rs. mn.

**Linking:** every forecast line links to the Assumptions sheet. No hard-coded numbers inside formulas.

**Checks:** balance sheet, cash and the half-year sums all show 0. Recalculate with 0 errors.

**Valuation sheet:** the JSW matrix.
- CMP, shares and market cap at the top.
- P/E, EV/EBITDA and P/BV blocks, each with three multiples across all years.
- The FY29E cell at the chosen multiple in yellow.
- The investor picks the multiple. No SME or size discount.
- Value on FY29E (for a December year-end company, the year to Dec-2028).

## 4. Report: format in REPORT_FORMAT.md, built with report_style.py
- 13-section outline (incl. Moat). Simple headings with no rules; pointers.
- Key-information table at the top.
- Every number comes from the model.
- About 4-5 pages.

## 5. Questions for management
- Rank the questions by how much each answer moves the target. Change one input at a time and recalculate (see `Qualiance_International/scripts/qfm_sens.py`).
- For each question give: why we ask, what we assume now (the Assumptions row), and the target if the answer differs.
- When the investor wants a short version, give 15-20 in chat.

## Always
- Save scripts in `<company>/scripts/`, never only in the scratchpad.
- Rs. and Rs. crore. No em-dashes. Every red flag cites the document and page.
- Before the report goes out, replace the CMP and peer multiples with Bloomberg figures.
