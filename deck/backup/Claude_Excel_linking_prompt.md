# Prompt for Claude for Excel: link the backup workbook to the models

Before you paste the prompt, open these five workbooks in the same Excel session. Use the exact file names below, or change the names in the prompt to match yours.

1. `JSW_Infra_Ramayapatnam_Backup.xlsx` (the backup; this is the one being edited)
2. `JSW_Infra_2.xlsx` (latest JSW Infra model)
3. `JSW_Infra_1.xlsx` (previous JSW Infra model, before the award)
4. `Adani_Ports__SEZ_1.xlsx` (APSEZ model)
5. `valuation_band_JSW_Infra.xlsx` (EV/EBITDA band data)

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
