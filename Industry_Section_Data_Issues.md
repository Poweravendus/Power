# Industry Section – Database Issues Found While Building the Slides

The databases were read only; nothing in them was changed. The workarounds used in the draft deck are listed so you can fix them at source.

## Must confirm before the deck goes out
| # | Workbook / sheet | Issue | What the deck does now |
|---|---|---|---|
| 1 | IEX_Buy_and_Sell_Bids_DAM / DAM | Sep-26 and Oct-26 look abnormal: buy bids 25–27bn units a month (~2x normal), night-hour sell bids <1,000 MWh, 421 / 350 hours at the Rs10 cap. Could be real or a paste error. | Shown as-is. **Likely genuine:** the daily Grid-India data shows non-solar shortages on 28 of 30 days in Sep-26, up to 7.7GW, and 22 days in Oct-26. Still worth a check against IEX. |
| 2 | Renewable_All_Bids_Master / ALL Schemes-Final | Probable duplicate: rows 3–7 (SECI ISTS XVII 2GW + 4GWh, Dec-24) and rows 11–15 (SECI Solar 2GW with 4GWh, Oct-24) have the same winners and tariffs. | Kept as-is (FY25 total 43.3GW). If it is a duplicate, FY25 falls to ~41.3GW and Solar+ESS to ~4.4GW. |
| 3 | Bids master col U | BESS tariffs are mixed text; bare numbers (2.38, 3.9, 6.45…) are assumed to be Rs lakh/MW/month. UPPCL 6.45 and NVVN 6.64–6.65 look high. | Used as Rs lakh/MW/month on the BESS tariff slide. Please confirm the units. |

## Fixed in the deck (fix at source)
| # | Workbook / sheet | Issue | Fix used in the deck |
|---|---|---|---|
| 4 | Power DB / India - Installed Capacity | The FY25 annual column holds Apr-25 values (gas 20.1GW instead of 25.2GW, total 467.9 instead of 475.9GW). | Mar-25 monthly column used for FY25. |
| 5 | Power DB / India - Installed Capacity | In Apr-25, CEA dropped ~5.1GW of gas and ~2.5GW of coal from its list. This makes FY26 net additions look low. | FY26 coal and gas additions exclude this reclassification (footnoted). |
| 6 | Power DB / PLFs | FY26 annual PLF cells don't match the sheet's own monthly data (All-India 59.7% vs 65.2% monthly average; Central 63.4% vs 69.5%). | FY PLF = average of monthly PLFs. |
| 7 | Power DB / India - Installed Capacity | FY26 renewables ownership (Central/State/Private) is blank, so FY26 Private total shows 88.9GW. | Ownership slide uses FY25. |
| 8 | Power DB / Generation | Private thermal generation switches between the "Pvt. Utilities" and "IPP" rows around FY20–21. | IPP and Pvt. Utilities combined as "Private". |
| 9 | Transmission_Master / Monthly | The YTDFY27 block (H42:H81) covers only Apr–Jun-26. | Recomputed Apr–Oct-26 from the monthly block. |
| 10 | Transmission_Master / Bids, Summary | "Power Grid" and "Adani Energy Solutions" (rows 196–197) don't match the Summary labels PGCIL / Adani Transmission, so Rs61bn lands in Others. The total columns also leave out FY25–27. | Names normalised and recomputed from all 195 rows. |
| 11 | Transmission_Master | The FY26 MVA target is 126,007 in one block and 152,002 (sum of monthly targets) in another. | Annual block (126,007) used. |
| 12 | IEX / DAM | 575 May-26 rows are tagged Month = Apr-26, and the Oct-26 rows are tagged FY26. The pivots (DAM_Hourly Price / Volumes) are therefore wrong for Apr–May-26. | All IEX series recomputed by actual date. |
| 13 | Bids master / Charts, Player Wise | The "JSW" lookups return 0 because the data says "JSW Energy". There are also 12 hardcoded award-FY cells (1.2GW solar Feb-22 booked in FY23; 1.2GW wind Jun-19 booked in FY19). | Developer shares computed from the raw list. Award-FY kept as in the DB. |
| 14 | Power DB / Solar Module Sold vs DCR | FY26 DCR module sales are 17,348MW in one sheet and 16,190MW in the other; cells are 5,745 vs 5,687MW. | "Solar Module/Cell Sold" sheets used (latest, to Oct-26). |
| 15 | Power DB / Renewables rows 62–78 (Mercom split) | FY26 utility additions are a round 15,000MW (likely a plug), and off-grid is 13.1GW vs MNRE 5.8GW. | Only MNRE categories used (ground-mounted, rooftop, hybrid, off-grid). |

## Not in the databases (slides not built)
- Weather / monsoon rainfall and demand drivers (data centres, EVs, green hydrogen).
- Category-wise consumption (industrial, domestic, agri).
- Thermal and hydro project-wise under-construction pipeline (CEA Broad Status Report).
- Nuclear pipeline.
- Pumped storage (PSP) pipeline.
- Unsigned PPA/PSA backlog: the bids master has no PPA-signed flag after FY22.
- IEX buyer/seller split by customer type; RTM, GDAM and TAM monthly series (RTM raw stops Jul-25); market coupling.
- Wind turbine (WTG) manufacturing and OEM shares; BESS cell manufacturing; Chinese tech curbs.
- Developer-wise thermal PLFs: the private plant sheet's capacity totals leave out PPGCL, AEML and Utkal from Nov-25, which overstates PLFs.

## Context claims in the commentary to fact-check
These are not from the databases:
- FY26 weak demand due to an early monsoon and mild summer.
- The FY26 solar rush ahead of ALMM List-II (cells from Jun-26).
- The 2025 law opening nuclear to private players.
- The ~80GW coal plan by FY32.
- PM Surya Ghar driving rooftop growth.
- VGF support for state BESS tenders.

## Day-wise peak demand file
- Daily data covers 1-Sep-23 to 13-Dec-26; 1–14 Feb 2024 is missing.
- The 'Solar-Non-solar' sheet (Jan-19 to Oct-26) matches my calculation from the daily rows for 36 of 38 overlapping months. Nov-24 and Jun-25 show small differences in the shortage figures (under 1GW). Nov-26 was computed from the daily data.

## Inputs taken from Avendus Spark Strategy (Dec-26)
- State-wise rainfall deviation (last 6 months to Dec-26) and reservoir levels (South 51% / All-India 79% of the 10-year normal) feed the monsoon-vs-demand slide and the hydro commentary.
- The state rainfall figures were read off the report's map labels. Check them against IMD before publishing.

## Demand drivers – external inputs
- **Consumption by segment and industrial consumption by source (FY19–FY26):** CEA data as used in the Avendus Spark CleanMax initiation (Sep-26). **FY25–FY26 are estimates**: domestic, commercial, agri and traction all show identical +5.2% (FY25) and +0.9% (FY26) growth. The slides use FY24 as the last actual year for CAGRs and shares.
- The India Power Sector Outlook (Jul-26) has a different FY26E category split (domestic 406 vs 392bn units) on a different basis; not used.
- **Room-AC volumes and penetration:** user-supplied Avendus Spark consumer durables chart (FY26 11.3mn). This supersedes the Outlook deck's model figures (FY26 12.6mn).
- **Industrial output index (IIP):** taken from the India Power Sector Outlook (Jul-26), old base 2011-12.
- **Hyperscaler RE contracting:** from the CleanMax initiation. This measures procurement, not data-centre load.

## Section 2 update (18-Dec-2026) – status of earlier items
- #4 confirmed: CEA's official 31-Mar-2025 report shows coal+lignite 221,813MW and gas 24,533MW (= the monthly Mar-25 column). The FY25 annual column holds post-30-Apr-2025 figures. Not changed in the database (fix at source: point AB5:AB10 to the Mar-25 column).
- #5 explained: from 30-Apr-2025 CEA *temporarily removed* long-outage units (2,825MW coal, 4,400.84MW gas, 100MW nuclear); a second removal on 31-Aug-2026 (370MW coal/lignite, 978.4MW gas, 300.9MW diesel). Not retirements.
- #6 fixed in v2: FY26 PLFs replaced with CEA official (All-India 65.18%).
- #7 fixed in v2: FY26 RE ownership filled from CEA Mar-26 (CEA labels the RE sector split provisional).
- Not obtainable: plant availability (PAF) after FY18 (CEA stopped publishing); Grid-India daily evening-peak generation mix (site refuses connections from this environment – needs manual download).

## Thermal section (20-Dec-2026) – issues found
- **Dec-25 deck, slide 20 (thermal target vs actual):** text says targets were missed in 11 of 19 years; CEA data and the deck's own chart show **14 of 19**. FY25 actual (2,840MW) has no official source (CEA: 4,530MW gross). NTPC series has errors in FY09, FY15 (includes NLC's Tuticorin), FY16, FY17 (omits 1,550MW), FY19 (omits Solapur U2) and FY25–26 (switches to standalone). Corrected series in S3_Thermal_Targets.
- **GenCap Jul-26, slide 18 (coal pipeline):** Adani "23.9GW under construction" mixes projects CEA does not list (Kawai Ph-II/III, Raigarh Ph-III = 4.8GW) and double-counts Mahan; CEA lists 17.6GW for Adani. Only Anuppur's Rs5.838/kWh tariff could be verified. See S3_Adani_Reconciliation.
- **GenCap slide 15 (coal by owner, May-26):** several owner totals differ from CEA's Nov-26 station data (UPRVUNL 6.8 vs 9.1GW, TSGENCO 5.8 vs 7.2GW, NTPC JVs 13.0 vs 9.3GW, Essar 3.6 vs 1.2GW – Mahan now Adani).
- **Your Private plant-wise sheet:** covers only part of Adani's and others' fleets; owner PLFs in the deck use CEA's station-wise report instead. Owner attribution of acquired plants (Coastal Energen, Butibori, Simhapuri) is low-confidence – please verify.
- **Not obtainable:** Indonesian HBA coal prices Oct-23 to Oct-26 (official site down); merchant volumes for Tata, Torrent, CESC (not disclosed).
