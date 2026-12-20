# T2 – Coal: CIL volumes, realisations, all-India supply, imports, international prices

Collected 20-Dec-2026. All numbers come from the documents named below. Nothing was estimated.
A few monthly figures are **arithmetic derivations from official cumulative figures**; each one is flagged `DERIVED` in its source column.
Raw downloads are in `raw/` (cil/, moc/, cea/, hba/, deck/). Parsing scripts are in `scripts/`.
In source paths, "coalindia.in/documents/..." means https://www.coalindia.in/documents/... and "coal.gov.in/..." means https://www.coal.gov.in/...

## Files
| File | Content |
|---|---|
| cil_annual_production_offtake.csv | CIL production, offtake, sector-table despatch and power-utility despatch, FY07–FY26 + FY27 Apr–Nov; deck slide 57 despatch alongside |
| cil_monthly_production_offtake.csv | CIL monthly production and offtake, Apr-24 to Nov-26 (first-reported and revised), plus CIL despatch to power |
| allindia_coal_production_despatch.csv | All-India production and despatch by CIL, SCCL and captive/others, with despatch to power and CPP, FY20–FY26 + FY27 Apr–Nov |
| india_coal_imports.csv | Total, coking and non-coking imports; power-sector imports (ICB plants, blending at DCB plants), FY20–FY26 + FY27 YTD |
| cil_realisation_fsa_eauction.csv | FSA and e-auction Rs/t in long format, with a `basis` column (4 bases, see below) |
| intl_thermal_coal_prices_monthly.csv | World Bank Australia and South Africa monthly, Jan-19 to Nov-26; deck slide 59 Aus/SA/Indonesia(HBA) to Sep-23 as cross-check |
| wb_pinksheet_coal_monthly.csv | Raw World Bank extract (Jan-19 to Nov-26) |
| deck_sep23_slide59_coal_prices.csv | Full deck chart93 cache, Mar-17 to Sep-23 (Aus, SA, Indonesia, China) |
| indonesia_hba_official_points.csv | The only official ESDM HBA values verified (see gaps) |

## 1. CIL production and offtake
* **Annual FY07–FY26.** Production and offtake come from the "Production of Coal / Off-take of Coal (million tonnes)" KPI table in each CIL Annual Report Directors' Report. Each AR gives the current and previous year, and some give 3 years. The AR links are listed per row. FY25 is the restated figure in the FY26 Integrated AR (781.06 / 762.98). FY26 is 768.19 / 744.83.
* `cil_despatch_mt_sector_table` is the "Sector-wise despatch" annexure total. It excludes colliery consumption, so it differs slightly from offtake. It matches the deck's slide-57 "Despatch" series exactly for FY11–FY14, FY18 and FY22. FY07–FY10 are blank because those ARs only give total offtake including colliery consumption. The deck's FY07–FY09 values (348/372/400) are rounded and their source is unknown.
* `cil_despatch_to_power_util_mt` is the "Power (Util)" row of the same annexure. From FY17 it includes e-auction despatch to power. For FY07–FY10 the row is "Power (Util) Raw Coal" and includes washery feed (footnote in those ARs). FY08 (280.15) is taken from the 10-year table in AR 2007-08.
* FY26 detail from the FY26 AR: power 588.01 vs target 668, and FY25 616.17. The MoC MSG Mar-26 gives CIL power 588.63, a minor difference.
* **Monthly.** Source is the CIL "Provisional Production and Off-take Performance" letters to BSE/NSE (https://www.coalindia.in/performance/physical/). Most annexures are scanned images. I read them visually or from OCR text and accepted values only when they agreed with the printed growth % and the YTD arithmetic.
  * `first_reported` is the current-month value in that month's release.
  * `revised` is the "same period last year" value in the release 12 months later. CIL does revise offtake, typically by +0.5 to +1 MT per month.
  * Monthly first-reported values therefore do not add up to later YTDs. FY27 Apr–Nov monthly offtake sums to 520.7 against the reported YTD of 523.9. FY25 revised monthly production sums to 781.16 against the annual 781.06.
* **Monthly gaps and substitutes:**
  * The CIL site does not list releases for May-24, Jul-24, Sep-24 and Dec-24. Their revised values come from the FY26 releases.
  * The Feb-26 CIL release is not listed. Feb-26 uses the MoC Monthly Coal Statistics (MSG) Feb-2026: CIL production 74.66, offtake 62.813.
  * First-reported values for Apr-24, Jun-24, Oct-24, Jan-25 and Mar-25 were not read (image-only PDFs, not needed for the revised series).
* **CIL monthly despatch to power** comes from the "Despatch of Coal by CIL" sector table in the MoC MSG PDFs (coal.gov.in/sites/default/files/YYYY-MM/msg-<mon><yy>.pdf). It uses the second "Power" row. The first row is all-India; the SCCL and captive rows follow.
  * The MSGs for Sep-25, Aug-26 and Oct-26 could not be found.
  * Aug-26 (49.29), Oct-26 (57.05) and Sep-24 (45.52) are DERIVED from cumulative figures.
  * FY24/25 months use the LY column of the FY26 MSGs.

## 2. CIL realisation (Rs/t)
CIL publishes per-tonne realisation on **different bases**, and the bases cannot be spliced together:
* **A – deck base FY10–FY23.** This is the cache of chart89 on slide 57 of the user's deck. The linked workbook ("for PPT_2QFY24 report.xlsx") was not available, so the definition cannot be verified.
  * FY23 e-auction is 7,312 and FY23 FSA is 2,231.
  * Neither matches any CIL-published basis found. CIL's net-basis Q4FY23 e-auction was 4,526. Gross "sale of product" FSA was 1,998 even in FY25.
  * The deck's FY24E–FY27E values are the analyst's estimates and are **not** included.
* **B – Net sales / qty ("Consolidated Statement of Sales")** from Q4 analyst presentations.
  * FY24: FSA 1,536.20, e-auction 3,066.10. FY25: FSA 1,514.03, e-auction 2,541.37.
  * Q4 quarters for FY21–FY25 are included.
  * This table is not in the FY26/FY27 presentations.
* **C – "Sale of coal (excl. other charges)" / qty** from the FY26 and Q2FY27 presentations.
  * FY25: 1,432.08 / 2,423.80. FY26: 1,443.52 / 2,259.74.
  * Q2FY27: 1,509.53 / 2,283.38. H1FY27: 1,471.52 / 2,303.34.
* **D – "Sale of product" (incl. other charges, i.e. billing realisation)** from the same presentations.
  * FY25: 1,997.77 / 3,122.64. FY26: 2,082.66 / 2,961.87.
  * **Latest quarter, Q2FY27: FSA 2,191.94, e-auction 3,082.21.** Q2FY26 was 2,103.60 / 2,973.32.
  * The press-reported "Rs 3,082 e-auction" figure is on this basis.
* **Gap:** official annual FSA and e-auction Rs/t for FY10–FY23 on bases B, C or D was not compiled. Older full-year presentations are not on coalindia.in; FY19–FY23 only have 6-page Q4-only decks. Q4FY19 OCR was garbled and was skipped.
* Recommendation: for a chart, use basis C or D for FY25 onward and do not append it to the deck series.

## 3. All-India production, despatch and imports
* **Production and despatch:** MoC Monthly Coal Statistics (MSG) March editions. For FY23–FY25 the revised LY column of the following March edition is used; the own-year values are in the note column.
  * FY20/21/22 come from MSG Mar-2022, which carries three years.
  * FY26: production 1,040.83, despatch 1,019.50, power 807.50.
  * FY27 Apr–Nov (MSG Nov-26): production 637.57, despatch 714.08, power 569.79, CPP 38.56.
  * The "power" definition differs between editions. FY24 power is 809.64 in MSG Mar-24 but 796.09 in MSG Mar-25 (LY column).
* **Imports (DGCI&S via MoC):**
  * FY22–FY26 totals and the coking/non-coking split come from the table at https://www.coal.gov.in/major-statistics/production-and-supplies.
    * FY26 total 246.37 MT (coking 66.33, non-coking 180.04).
    * FY27 Apr–Sep 122.38 MT, provisional.
  * Sector split for FY21–FY25 is from MoC Annual Report 2025-26 ch.9. That table differs slightly for FY22: 208.63 vs 208.93.
  * FY20 (248.537) is from MoC Provisional Coal Statistics 2020-21.
* **Power-plant imports (CEA Fuel Management Division monthly import report, npp.gov.in):**
  * FY24 65.73 (blending 23.92, ICB 41.81).
  * FY25 62.57 (14.02 / 48.55).
  * FY26 45.38 (6.76 / 38.62). PIB 27-Jul-2026 also gives 45.4.
  * FY27 Apr–Oct 29.77 (4.00 / 25.76).
  * The Nov-26 CEA report is not yet published (404).
  * **FY20 power imports are blank** because the CEA reports for 2020/2021 are not on npp.gov.in.
* PIB 01-Nov-2026 headlines "104.57 MT in Aug-2026 vs 111.05 MT". Given its scale this must be cumulative, but the release labels it as a month, so it is only cited in a note and not used as data.

## 4. International thermal coal prices (USD/t)
* **World Bank Pink Sheet monthly** file, updated 02-Dec-2026, with data to Nov-2026: https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx (sheet "Monthly Prices", columns "Coal, Australian" and "Coal, South African **").
  * Australia is FOB Newcastle 6,000 kcal/kg. It is the futures price from Feb-2022 and spot before that.
  * South Africa is FOB Richards Bay 6,000 NAR. The WB marks Jun–Nov 2022, several 2023 months and Jan–May 2024 as **estimates based on similar benchmarks**.
  * Latest values: Nov-26 Australia 146.4, South Africa 100.8. Oct-26: 152.3 / 100.0. Nov-25: 112.6 / 91.6.
  * An older file at a different URL (updated Jan-2026) was also downloaded and is kept only in raw/.
* **Cross-check against deck slide 59** (Bloomberg; chart cache only, the linked workbook is not available):
  * Australia matches the WB closely over 57 overlapping months (mean difference +0.8, max 9).
  * South Africa diverges by up to 85 USD/t in Jun–Nov 2022, which are the WB-estimated months. Bloomberg's Richards Bay series is not the same as the WB's estimated values.
  * One point in the deck cache has no date (idx 79: Aus 426, SA 328.87, Indo 330.97, China 224.4) and was dropped.
* **Indonesia (HBA): MAJOR GAP.**
  * The official ESDM Minerba HBA page (minerba.esdm.go.id/harga_acuan) was under maintenance ("Sistem Sedang Dalam Perbaikan"). ESDM's news site has no search or list, and the World Bank does not carry Indonesian coal.
  * The deck's Indonesia series (equal to HBA, e.g. Mar-22 203.69) covers Jan-19 to Sep-23 and is in the prices CSV.
  * Verified official ESDM values: Nov-23 139.80; Dec-25 (period II) 100.81; Nov-26 period I 125.60 and period II 130.81; Dec-26 period I 136.01 and period II 136.48.
  * Oct-23 to Oct-26 is **blank**.
  * Methodology breaks: HBA has been semi-monthly since 2025 and has been based on Indonesian actual FOB sales (Kepmen ESDM 268/2025) rather than the old index formula. Pre- and post-2025 values are therefore not like-for-like.
  * To fill the gap, use ESDM's archive when the Minerba site is back up, or a licensed series (Argus/McCloskey ICI).

## Other caveats
* The MSG Nov-26 all-India Nov-26 production is 97.42 MT. Press reports cite 96.59 MT, and 636.47 for the YTD against the MSG's 637.57. The MSG PDF is used.
* PIB 02-Apr-2026 gives FY26 captive/commercial production of 210.46 and despatch of 204.61. The MSG "Captives/Others" figures are 214.69 and 212.55 because the coverage differs.
