# Prompt for Claude for Excel: link the backup workbook to the models

Before you paste the prompt, open these five workbooks in the same Excel session. Use the exact file names below, or change the names in the prompt to match yours.

1. `JSW_Infra_Ramayapatnam_Backup.xlsx` (the backup; this is the one being edited)
2. `JSW Infra_2.xlsx` (latest JSW Infra model)
3. `JSW Infra_1.xlsx` (previous JSW Infra model, before the award)
4. `Adani Ports & SEZ_1.xlsx` (APSEZ model)
5. `valuation band_JSW Infra.xlsx` (EV/EBITDA band data)

---

## Prompt (copy everything below this line)

You are editing `JSW_Infra_Ramayapatnam_Backup.xlsx`. The other open workbooks are its source models. Work in the backup only. Do not change anything in the source models.

**Goal:** replace every pasted model value in the backup with a live external link to the model cell it came from. The `Link_Map` sheet is the instruction list.

**How `Link_Map` is laid out**

- The header is on row 4; the data starts on row 5.
- Column B is the backup sheet. Column C is the backup cell. Column D is the value pasted now.
- Column E is the model file name.
- Column F is the model reference. It is written without the workbook name, for example `Consol!P180+Consol!P181` or `'Ramayapatnam Valuation'!D164`.
- Column G is a description.

There are 3,489 rows:

| Model file | Links |
|---|---|
| `valuation_band_JSW_Infra.xlsx` | 2,150 (sheet `Valuation Band`, the EV/EBITDA band series) |
| `JSW_Infra_2.xlsx` | 1,285 (sheets `NewFinSumm`, `Assumptions`, `Consol`, `Valuation`, `Ramayapatnam Valuation`, `Ramayapatnam`) |
| `Adani_Ports__SEZ_1.xlsx` | 52 (sheets `New FinSumm`, `Krishnapatnam`) |
| `JSW_Infra_1.xlsx` | 2 (sheet `Valuation`) |

**Steps**

1. For each row of `Link_Map`, build the formula by putting the workbook name before every sheet reference in column F.
   - Example: `Consol!P180+Consol!P181` becomes `='[JSW_Infra_2.xlsx]Consol'!P180+'[JSW_Infra_2.xlsx]Consol'!P181`.
   - Example: `'Ramayapatnam Valuation'!D164` becomes `='[JSW_Infra_2.xlsx]Ramayapatnam Valuation'!D164`.
   - Always wrap the workbook-and-sheet part in single quotes, because several sheet names contain spaces.
   - Keep any arithmetic in column F (`+`, `-`, `*`, `/`, `SUM`) exactly as written.
2. Write that formula into the backup sheet and cell named in columns B and C. Overwrite the pasted value.
3. Keep the cell's existing number format, alignment, borders and fill. Change only the font colour to **red** (`FF0000`), which marks a link to another file.
4. Do **not** touch any other cell. In particular, leave every formula in black font alone. Those are calculations inside the backup (sums, CAGRs, ROCE, waterfalls, checks) that read from the linked cells and will update by themselves.
5. Do not touch the charts. They point at ranges in the backup sheets and will refresh once the links are in.
6. The band data on `S12_Valuation` (2,150 links: dates and EV/EBITDA values) maps one-to-one, row by row, onto the `Valuation Band` sheet. Link it the same way; don't paste values.
7. After linking, recalculate. Then add a column H to `Link_Map` headed "Linked value" with a formula that reads back the backup cell (e.g. `='S07_ChangeEst'!D6`). Add a column I headed "Difference" with `=H5-D5` for numbers. Use conditional formatting to highlight in red any row where the absolute difference is more than 0.5% of the value now, or where the linked cell shows an error.
8. On a new sheet `Link_Check`, list:
   - each mismatch or error row: backup cell, value now, linked value, model reference;
   - each `Link_Map` row you could not link, and why (for example, the sheet name was not found in the model);
   - the count of links made, by model file.
9. Do not delete or rewrite any row of `Link_Map`, `Sources`, `Open_Issues` or the slide sheets' claim tables.

**What a mismatch means:** the model has changed since the backup was built (15-Dec-2026), or a reference points to the wrong row. Do not "fix" a mismatch by changing the reference. Report it in `Link_Check` and leave the decision to me.

When you finish, tell me:
- how many links were made;
- how many mismatches and errors there are;
- the five largest differences.


---

## Follow-up prompt: for the copy you have already linked (15-Dec run)

Use this on the backup you've already linked. It adds the 11 inputs the first run found unlinked, plus the two fixes it reported. Don't re-run the full prompt above on that file.

Copy everything below this line.

In `JSW_Infra_Ramayapatnam_Backup.xlsx` (already linked to the models), make only these changes. The source models are open as `JSW Infra_2.xlsx` and `Adani Ports & SEZ_1.xlsx`.

1. Replace each of these hard-coded blue inputs with a red external link to the cell shown. Keep each cell's number format.

| Backup cell | Link to |
|---|---|
| S02_FrontPage!D41 | `'[JSW Infra_2.xlsx]Valuation'!C2` (CMP) |
| S13_ValSummary!C8 | `'[JSW Infra_2.xlsx]Valuation'!C2` (CMP) |
| S13_ValSummary!D8 | `'[JSW Infra_2.xlsx]NewFinSumm'!L75` (shares, FY27E) |
| S13_ValSummary!H7 | `'[Adani Ports & SEZ_1.xlsx]Put it briefly'!G44` (APSEZ TP; shows 2,180 at #,##0) |
| S07_KeniEcon!C13 | `'[JSW Infra_2.xlsx]Assumptions'!BD1634` (Keni depreciation rate) |
| S07_KeniEcon!D13 | `'[JSW Infra_2.xlsx]Assumptions'!BD1641` (Ramayapatnam depreciation rate) |
| S07_KeniEcon!C14 | `'[JSW Infra_2.xlsx]Ramayapatnam'!N213` (tax rate) |
| S07_KeniEcon!D14 | `'[JSW Infra_2.xlsx]Ramayapatnam'!N213` (tax rate) |
| S07_KeniEcon!D15 | `'[JSW Infra_2.xlsx]Ramayapatnam'!N211` (revenue share 10.08%) |
| S06_Krishnapatnam!C50 | `'[JSW Infra_2.xlsx]Ramayapatnam'!N211` (revenue share 10.08%) |
| S08_ValueFlow!C22 | `'[JSW Infra_2.xlsx]Ramayapatnam'!N212` (APMB stake 12%) |

2. In the `S12_Valuation` claim table, find the "~13% upside" formula `=ROUND(…,-1)/318.3-1`. Replace `318.3` with `'S02_FrontPage'!D41`.

3. Fill S08_ValueFlow!C14, E14, C20 and E20 yellow (`FFFF00`). They are analyst assumptions, not model values: 18x EV/EBITDA and 80% project debt. Leave them as values.

4. Leave these as hard inputs. They are not model values:
   - S13_ValSummary!C7 (Adani Ports CMP 1,837.9, market data, 15-Dec);
   - S04_Story!D89 (Phase II +34 MTPA; the model's Ramayapatnam capacity row stays at 34 through FY32E);
   - S08_ValueFlow!E13, E18 and E23 (zeros for Keni: no revenue share, no premium, no state stake).

5. In `Link_Map` column E, replace `JSW_Infra_2.xlsx` with `JSW Infra_2.xlsx`, `JSW_Infra_1.xlsx` with `JSW Infra_1.xlsx`, `Adani_Ports__SEZ_1.xlsx` with `Adani Ports & SEZ_1.xlsx`, and `valuation_band_JSW_Infra.xlsx` with `valuation band_JSW Infra.xlsx`. In column F, replace `Ramayapatnam Valuation!` with `'Ramayapatnam Valuation'!` wherever it is not already quoted.

6. Add the 11 links from step 1 to the bottom of `Link_Map` in the same layout. Then recalculate, and confirm each linked value equals the value it replaced:
   - CMP 318.3;
   - shares 2,330;
   - APSEZ TP 2,179.5;
   - depreciation rate 4.5%;
   - tax rate 25.17%;
   - revenue share 10.08%;
   - APMB stake 12%.

   List any difference. Change nothing else.
