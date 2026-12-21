# Power models – review guide and linking plan (Claude for Excel prompts)

Prepared 20-Dec-2026. Covers the demand-supply model review (items 1–5 and part of 7), the new RE hub, and how to link all files one way.

---

## 0. What is in the zip (Power_Models_for_Linking.zip)
Unzip everything into **one folder**, open all files in desktop Excel, then run the prompts in section C in order. The files are already renamed to the target names used in the prompts:

| File in zip | Was | Feeds |
|---|---|---|
| India_Power_Demand_Supply_Model.xlsx | India_Power_Demand_Supply_Model_v3.xlsx (reviewed copy of your model) | – (the target) |
| India_Power_Sector_DataBase.xlsx | India_Power_Sector_DataBase_v2.xlsx (with RE_Hub, RE_CEA_UC) | Model: installed capacity, PLFs, solar and wind (RE_Hub) |
| CI_Database.xlsx | CI_Database_1_v2.xlsx | Power DB RE_Hub (C&I solar and wind) |
| India_BESS_Database.xlsx | your India_BESS_Database_Model.xlsx (unchanged) | Model: BESS additions |
| India Day-Wise Peak Demand.xlsx | your file (unchanged; name kept) | Model: Monthly sheet |
| Linking_Plan_and_Claude_for_Excel_Prompts.md | this guide | |

Not included (they do not feed the model): NTPC / JSW / Torrent models (their unit dates are typed into the model, sources in its Change_Log), Renewable_All Bids Master and Renewables_Master (they only fed old award rows in the Power DB, which Prompt 2 freezes as values).

When Excel asks to update links on opening, choose **Don't update** until the prompts have repointed them.

---

## A. Files to review

| # | File (this delivery) | What changed | Where to look |
|---|---|---|---|
| 1 | `India_Power_Demand_Supply_Model_v3.xlsx` | Demand base, coal, hydro/PSP, BESS, solar/wind, retirements, two circular references fixed, evening coal and BESS calibration | `Change_Log` sheet (every edited cell: old, new, why, approved by) |
| 2 | `India_Power_Sector_DataBase_v2.xlsx` | New sheets `RE_CEA_UC` (CEA's under-construction RE list) and `RE_Hub`; Renewables rows 109 and 141 (FY27–FY34) now read RE_Hub | `RE_Change_Log` sheet |
| 3 | `CI_Database_1_v2.xlsx` | Captive AD46 (FY27 C&I solar 14,400) and AJ46:AK47 (FY33–34 held at FY32 level) | `Change_Log` sheet |

Not changed (still yours as sent): India BESS Database, Renewable_All Bids Master, Renewables_Master, NTPC / JSW / Torrent models, India Day-Wise Peak Demand.

### Assumptions I set while you were away (all logged, all easy to reverse)
| Assumption | Value | Where | Basis |
|---|---|---|---|
| Evening coal availability | +2 pts on your FY27 step (all later years follow) | Model with Storage AC223:AC225 | Your request to move deficits closer to the original; MoP evidence is ~82% coal at the non-solar peak |
| BESS FY28 additions | BESS database +5,000 MW | Model with Storage AD185 | Your request (calibration) |
| Wind conversion rate | 20% of available pipeline per year (was 30%) | RE_Hub F43:M43 | FY27 shows ~20% of CEA-due wind getting built; 30% gave 12–14 GW/yr vs a record of ~6 GW |
| PM Surya Ghar rooftop | FY28 10 GW, FY29 7.5 GW, then 5 GW | RE_Hub row 23 and model UC row 227 | Rooftop ran at ~19 GW/yr in Apr–Nov 2026; scheme period ends Mar-27 |
| FY33–34 blanks | Held at FY32 level (C&I solar 12 GW, C&I wind 2 GW, C&I rooftop 2 GW, KUSUM 2 GW, PM Surya Ghar 5 GW) | RE_Hub, model UC rows 227–229, C&I DB AJ46:AK47 | Sheets ended at FY32, so the model read zero |
| Others FY26 (AB123) | 17,423.34 MW (value) | Model with Storage | Circular reference; this is the value your Excel already held |

### Headline results (balance = supply − demand; negative = shortage)
| | FY27 | FY28 | FY29 | FY30 | FY31 | FY32 | FY33 | FY34 |
|---|---|---|---|---|---|---|---|---|
| Evening peak, GW – your original | −1.5 | −3.0 | +1.3 | +5.8 | +16.3 | +23.2 | +26.1 | +22.3 |
| Evening peak, GW – now | −0.6 | −5.2 | −0.3 | +6.7 | +24.6 | +37.4 | +41.7 | +43.0 |
| Energy, bn units – your original | +10.8 | +38.7 | +53.4 | +94.7 | +88.6 | +178.5 | +184.3 | +53.3 |
| Energy, bn units – now | −8.5 | +15.7 | +32.5 | +64.3 | +21.8 | +42.1 | +33.6 | −18.4 |

- FY27–FY30 evening is close to your original.
- FY31+ evening is higher because wind is higher. Hybrid award assumptions (15–30 GW/yr, 40% wind) keep wind at 9–12 GW/yr.
- Energy is lower throughout because utility solar now follows the CEA pipeline (~20–28 GW/yr) instead of award-lag (49–66 GW/yr in FY30–FY32).
- Open assumption items: demand growth 7%, evening wind (47%) and BESS (100% of MW) factors, future award levels, solar conversion path.

---

## B. Target architecture (one way, no back-links)

```
Renewable_All Bids Master ─┐ (later: "in CEA list" match → RE_Hub block D)
CEA UC RE list (quarterly) ─┼──► India_Power_Sector_DataBase: RE_CEA_UC ─► RE_Hub ─► Renewables rows 109 / 141 ─┐
CI_Database ────────────────┘    (C&I solar/wind → RE_Hub rows 21 / 25)                                         │
India_BESS_Database (BESS Estimates row 51) ───────────────────────────────────────────────────────────────────┼──► India_Power_Demand_Supply_Model
NTPC / JSW / Torrent models (unit CODs, kept as values with source in Change_Log) ─────────────────────────────┘
India Day-Wise Peak Demand ────────────────────────────────────────────────────────────────────────────────────► (Monthly sheet, unchanged)
```
Rules:
1. Data flows only from left to right. No file pulls numbers back from the demand-supply model.
2. One owner per number: C&I numbers live in CI_Database; RE totals are built in RE_Hub; BESS lives in the BESS database.
3. Stable file names, no "_1", "_2", "_v2", "_ketan" or "_Bear" suffixes. Rename once on the drive, then link:
   - `India_Power_Sector_DataBase.xlsx` (from v2)
   - `CI_Database.xlsx` (from CI_Database_1_v2)
   - `India_BESS_Database.xlsx`
   - `Renewable_All_Bids_Master.xlsx`
   - `India_Power_Demand_Supply_Model.xlsx` (from v3)
   - `NTPC.xlsx`, `JSW_Energy.xlsx`, `Torrent_Power.xlsx`
4. Keep all these files in one folder, and open the source files alongside the target when running a prompt.

---

## C. Claude for Excel prompts (run in this order)

Claude for Excel edits only the workbook that is active, so there is one prompt per workbook. Run Prompts 1-4 in order, each with the **target workbook active** and the named source workbooks open. Prompt 5 is a separate clean-up of your NTPC model. Before each prompt, save a backup.

### Prompt 1 – CI_Database.xlsx (cut back-links)
```
This workbook must not pull numbers from the demand-supply model or from other C&I files. Do the following and change no other cell:
1. Sheet "Captive", cells AD17:AI18, AD21:AI22 and AD26:AI26 (30 cells) read the utility capacity build-out from "India - Power Demand Supply Model_2.xlsx". Do NOT paste values (that would freeze old numbers). Instead change the link source to "India_Power_Demand_Supply_Model.xlsx" (Data > Edit Links > Change Source), so they read the reviewed model. These cells only read the model; nothing in them feeds back into it.
2. Sheet "Solar & Wind Capacity", cells D91:J92 link to "C&I Database_ketan.xlsx". Paste values. Add a note to D91: "Frozen from C&I Database_ketan, 20-Dec-26".
3. Sheet "Solar & Wind Capacity", cell J14 links to "India Power Sector_DataBase.xlsx". Paste value. Add a note: "Frozen; FY26 actual".
4. Confirm the only external link left is "India_Power_Demand_Supply_Model.xlsx" (used by Captive rows 17-26), and list any other link you find.
5. Do not change any value. Report the list of cells changed.
```

### Prompt 2 – India_Power_Sector_DataBase.xlsx (repoint inputs, cut back-links, link the hub)
```
Sources open: CI_Database.xlsx. Change only these cells:
1. Sheet "Renewables", cells AD71:AI71, AD74:AI74, AD75:AI75, AD77:AI77 (24 cells) link to "India - Power Demand Supply Model_2.xlsx". Paste values. Add a note to AD71: "Frozen 20-Dec-26; FY27+ solar segments now in RE_Hub".
2. Sheet "Renewables", cells U150:X150, W151:X151, W152:X152 link to "India - Power Demand Supply Model_Bear.xlsx". Paste values. Note on U150: "Frozen 20-Dec-26".
3. Sheet "Renewables", cells AB62:AC63, AB65:AC66, AB68:AC68, AB71:AC72, AB74:AC75, AB77:AC77 link to "C&I Database.xlsx". Change the link source to "CI_Database.xlsx" (Data > Edit Links > Change Source). The referenced sheet and cells are the same ('Solar & Wind Capacity' column J/K).
4. Sheet "RE_Hub": set F21:M21 to ='[CI_Database.xlsx]Captive'!AD46 … AK46 (FY27 to FY34, same column order), and F25:M25 to ='[CI_Database.xlsx]Captive'!AD47 … AK47. Keep the blue font, but make it green to mark a link.
5. Sheet "Renewables", cells AD82:AI83 and AD114:AI115 (24 cells) link to "Renewables_Master.xlsx" (old award-lag inputs, now memo only). Paste values and add a note on AD82: "Frozen 20-Dec-26; RE build now in RE_Hub".
5b. Sheet "Renewables", cells R82:AC83 and R114:AC114 link to "Renewable_All Bids Master.xlsx" (award history, memo only). Paste values and add a note on R82: "Frozen 20-Dec-26 from Renewable_All Bids Master".
6. Check that RE_Hub F57:M57 (total solar) and F62:M62 (total wind) are unchanged from before you started (FY27 49,657 and 5,637). Report any difference.
7. Report every cell changed and confirm the only external link left on sheets Renewables/RE_Hub is CI_Database.xlsx. The workbook has ~265 other external links on other sheets (older plant-wise and company files): list them by file name, but do not change them in this step.
```

### Prompt 3 – India_Power_Demand_Supply_Model.xlsx (point at the hub and the BESS database)
```
Sources open: India_Power_Sector_DataBase.xlsx, India_BESS_Database.xlsx. Change only these cells:
1. Data > Edit Links: change the source "India Power Sector_DataBase.xlsx" to "India_Power_Sector_DataBase.xlsx". All existing references (e.g. 'Under Construction Power Plants'!G225:N225 = Renewables row 109, G263:N263 = Renewables row 141) must keep pointing at the same sheet and cells.
2. Sheet "Under Construction Power Plants", FY27–FY34 are columns G:N; RE_Hub FY27–FY34 are columns F:M.
   - G224:N224 (C&I ground-mount) = '[India_Power_Sector_DataBase.xlsx]RE_Hub'!F21 − '[India_Power_Sector_DataBase.xlsx]RE_Hub'!F22, …, through M21−M22.
   - G227:N227 (rooftop PM Surya Ghar) = RE_Hub F23 … M23.
   - G228:N228 (rooftop C&I) = RE_Hub F22 … M22.
   - G229:N229 (KUSUM/off-grid) = RE_Hub F24 … M24.
   - F224, F225, F227, F228, F229 (FY26 column) link to "C&I Database_1.xlsx" 'Solar & Wind Capacity'!K20, K19, K21, K22, K23: paste values.
   Afterwards there should be no link left to "C&I Database_1.xlsx"; remove it in Edit Links.
3. Sheet "Model with Storage", row 185 (BESS additions, MW):
   - AC185 = '[India_BESS_Database.xlsx]BESS Estimates'!G51, AE185 = I51, AF185 = J51, AG185 = K51, AH185 = L51.
   - AD185 = '[India_BESS_Database.xlsx]BESS Estimates'!H51 + 5000, with a cell note: "+5,000 MW user calibration (20-Dec-26)".
   - Leave AI185:AJ185 as they are.
4. Do not change any other cell. Then check these values are unchanged (tolerance 1):
   - 'Under Construction Power Plants' G230:N230 = 49,657 / 52,728 / 51,971 / 45,804 / 40,202 / 39,051 / 35,025 / 31,513
   - 'Model with Storage' AC126:AJ126 = 7,281 / 24,370 / 42,351 / 58,465 / 77,400 / 90,733 / 104,233 / 118,733
   - 'Model with Storage' AC42:AJ42 (MW) = −619 / −5,186 / −348 / 6,734 / 24,600 / 37,442 / 41,724 / 42,976
   - 'Model with Storage' AC24:AJ24 (mn units) = −8,543 / 15,664 / 32,529 / 64,252 / 21,823 / 42,103 / 33,605 / −18,441
5. Add the changes to the "Change_Log" sheet (new rows, same columns) and report them.
```
(Values in step 4 are from my full recalculation of the delivered file. If Excel shows different values, report them rather than "fix" them.)

### Prompt 4 – India_BESS_Database.xlsx (parked update)
```
Sheet "Operational": add one row for Adani Green Energy, Khavda, Gujarat, BESS, 3,510 MWh, commissioned 08-Dec-2026 (Reg 30 filing; AGEL total operational 10,142 MWh), Include = 1, Confidence = High, Source = "Adani Green Reg 30, 08-Dec-2026". Use the same formulas and formats as the row above for MW (= MWh / hours) and COD FY. Do not change "BESS Estimates" inputs. Report how the FY27 actual-to-date total changes.
```

### Prompt 5 – NTPC.xlsx (parked clean-up; separate, not part of the model linking – run later with NTPC.xlsx open)
```
Sheet "Assumptions_Subs & JV": delete or zero the unit rows for Patratu Phase II (rows 492–493) and Obra/Anpara-D JV with UPRVUNL (rows 498–501). Keep the Sinnar Thermal Plant rows (495–496) although they sit in the "Obra UPRVUNL" group. Check cell C18 (stake for the Obra UPRVUNL group): it is blank, so Sinnar's share may not flow into profit; tell me what it feeds before changing it. Confirm FY27–FY30 capacity and earnings are unchanged, and report FY31–FY32 changes.
```

### Note – Renewables_Master.xlsx and Renewable_All Bids Master.xlsx
After Prompt 2, nothing links to these files any more. Renewables_Master can be archived; its award assumptions now sit in RE_Hub D34:M36. The Bids Master stays your awards database (later: the "in CEA list" match for RE_Hub block D).

---

## D. After linking: quarterly routine
1. When CEA publishes a new under-construction RE edition, paste it over `RE_CEA_UC` B6:M605, keeping the columns. Re-measure the solar and wind conversion rates (what CEA expected last quarter vs what got built) and update RE_Hub F42:M43.
2. Monthly: update RE_Hub row 13–14 (MNRE cumulative end-month) and the FY27 run-rate updates itself.
3. Company models: when NTPC / JSW / Torrent update unit dates, update the matching "Our CoD" cells in the model's Under Construction sheet (sources listed in its Change_Log).
