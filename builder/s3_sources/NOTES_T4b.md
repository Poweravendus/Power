# T4b – Coal+lignite PLF by owner group, FY24 / FY25 / FY26 / 8MFY26 (plus 8MFY27 re-test)

Built 20-Dec-2026. Extends T4 (`../T4/`). Nothing is estimated. All 36 monthly files from Apr-2023 to Mar-2026 were available, so **no month is missing**. The Apr–Nov 2026 data reuses T4's parsed files.

## Source
CEA OPM monthly generation report, **Sub-Report 16** (station-wise), published on NPP:
`https://npp.gov.in/public-reports/cea/monthly/generation/18_col_act/<YYYY>/<MON>/18_col_act-16_<YYYY>-<MON>.xls`
- Raw files are saved in `raw/<YYYY-MON>/r16.xls`.
- Sub-Reports 4, 5, 6 and 7 for Mar-24, Mar-25, Mar-26 and Nov-25 were also downloaded. They are used only as checks.

## Method (same as T4)
- **Parser:** `scripts/parse_r16.py`. This is T4's parser with one change: it detects the column layout. Files from Apr-23 to Mar-24 have the fuel in column B and capacity in column E. Later files have them in columns C and G. The patched parser reproduces T4's Nov-26 parse byte for byte (`cmp` identical).
- **Coal+lignite:** station rows whose utility subtotal fuel is `COAL`. Sub-Report 16 labels lignite as COAL.
- **Station-month denominator:** the same rule as T4's `owner_monthly.py`.
  - Normally capacity-hours = gen ÷ (station monthly PLF), i.e. the capacity-hours implied by CEA's own station PLF. This captures mid-month COD and derating.
  - If the station's PLF or generation is 0, the denominator is month-end monitored MW × hours in the month. Feb-2024 has 696 hours.
- **Period PLF:** Σ generation ÷ Σ denominators over all station-months in the period.
- **capacity_MW_end:** monitored MW in the last month of the period (Mar or Nov).
- **Owner groups:**
  - T4's rules are copied verbatim: `T4/ref/owner_map.csv` and the STATEGENCO dictionary in `build_owner.py`.
  - State-sector plants are grouped by genco. Unmapped central or private codes go to "Others".
  - Groups are on a **current-owner (T4) basis applied to all years**, so a plant acquired in, say, FY25 sits in its acquirer's group for FY24 too. To regroup on an as-owned basis, use `owner_detail_plf_FY24_FY26.csv`, which is at CEA utility-code / owner_detail level.
- **Sector:** as CEA classifies it in each month. Example: Goindwal Sahib (GVK) is Private until Dec-23 and PSPCL (State) from Jan-24.

## Files
- **`owner_plf_FY24_FY26.csv`** (main output): owner_group, sector, period, capacity_MW_end, generation_GWh, PLF_pct, station_months_with_data.
  - Periods: FY24, FY25, FY26, 8MFY26 (Apr–Nov 2025), and 8MFY27 (Apr–Nov 2026, the re-test).
  - Includes ALL Central / ALL State / ALL Private / ALL INDIA rows.
- `owner_detail_plf_FY24_FY26.csv`: the same at owner_detail level.
- `coal_lignite_station_months_Apr2023-Nov2026.csv`: every station-month with its owner, capacity, generation, PLF and denominator.
- `check_utility_ytd_vs_CEA_subreports5-7.csv`: our utility-code PLF compared with CEA's published year-to-date utility PLF.
- `ref/owner_map_additions.csv`: new code mappings.
- `scripts/`: parse_r16.py, build_fy.py, checks.py, check_util.py, check2.py and check3.py.

## Checks
1. **Reproduction of T4:** the new code was run on T4's Apr–Nov 2026 station files.
   - All 424 month × sector × owner coal+lignite rows in `T4/owner_monthly_plf_Apr-Nov2026.csv` match exactly on capacity, generation and PLF.
   - T4's Nov-26 *YTD* owner PLF in `owner_capacity_coal_gas_nov2026.csv` uses a different method: implied capacity-hours from the YTD PLF column. Generation is identical. PLF agrees within 0.05pp for every group except three:
     - RVUNL: 64.64 vs 63.08
     - Others-private: 66.35 vs 65.36
     - TSGENCO: 54.94 vs 54.88
   - The cause is mid-period capacity changes, which the YTD column handles differently.
2. **Sum of monthly generation = CEA year-to-date generation** in the closing-month file, for All-India and every period, to within 0.1 GWh:
   - FY24: 1,294,852 GWh
   - FY25: 1,331,867 GWh
   - FY26: 1,280,669 GWh
   - 8MFY26: 831,169 GWh
3. **All-India coal+lignite PLF against CEA's published figure:**

   | period | ours | CEA published | diff | source of CEA figure |
   |---|---|---|---|---|
   | FY24 | 69.01 | 69.09 | −0.08 | Sub-Report 4 Mar-24 "TOTAL THERMAL" APR–MAR PLF |
   | FY25 | 69.54 | 69.45 | +0.09 | |
   | FY26 | 65.17 | 65.18 | −0.01 | |
   | 8MFY26 | 63.73 | n/a | | the Sub-Report 16 YTD-column method gives 62.97 |

   - Residual differences come from CEA's YTD denominators. These are not the sum of monthly denominators; they treat units commissioned or derated in-year differently.
   - A second cause is generation from 0-MW "IMP" rows: ICCL and NALCO captive imports, 409 GWh in FY24 and 779 GWh in FY25, counted in "Others – private". Dropping them gives FY24 68.99 and FY25 69.50.
4. **Sector totals:**

   | | FY24 | FY25 | FY26 | 8MFY26 |
   |---|---|---|---|---|
   | Central | 75.05 | 75.28 | 69.47 | 67.80 |
   | State | 64.42 | 63.21 | 58.08 | 56.13 |
   | Private | 67.61 | 70.08 | 67.95 | 67.23 |
   | All India | 69.01 | 69.54 | 65.17 | 63.73 |

   - Sub-Report 4 uses a different sector split (State / PVT UTIL / IPP, with Central including gas), so it is not directly comparable at sector level.
5. **Utility-level check against CEA Sub-Reports 5, 6 and 7** (coal-only codes).
   - Our summed-month PLF equals CEA's published YTD PLF within 0.1pp for:
     - FY24: 69 of 73 utilities
     - FY25: 75 of 77
     - FY26: 65 of 70
     - 8MFY26: 65 of 71
   - This includes ADANI, CGPL, SPL, RPSCL, JSWEL, JSWBL, JPL, SEIL, LPGCL, HEL, TSPL and BALCO, mostly to 0.01pp.
   - Exceptions are utilities that added or derated units mid-period. For these, CEA's YTD figure uses a denominator that is not the sum of monthly ones:
     - UPRVUNL FY24: −1.15
     - TSGENCO FY25: −0.75
     - VEDANTA FY26: −1.66; 8MFY26: +8.0
     - MEL 8MFY26: +9.5
     - SCL: +2.5 to +4
     - MPPGCL: +0.8 to +1.3
   - JPLS and JSWMPL differ only because of code renames inside the year: Simhapuri SEPL→JPLS and KSK WPCL→JSWMPL. The group totals are unaffected.

## New mappings (codes not in T4's owner_map, same rules; `ref/owner_map_additions.csv`)
| CEA code (period seen) | plant | group | confidence |
|---|---|---|---|
| APL (Apr-23..Mar-24) | Adani Power Ltd plants, later code ADANI | Adani Power | high |
| UPCL, GCEL, REGL (Apr–Jul 23) | Udupi 1,200; Raikheda 1,370; Raigarh 600 (Adani subsidiaries, later under APL/ADANI) | Adani Power | high |
| CEPL (Apr-23..May-25) | Coastal Energen Muthiara 1,200 (later MPGL) | Adani Power | **low** (as T4's MPGL) |
| WPCL (Apr-23..Dec-25) | KSK Mahanadi Akaltara 1,800 + Wardha Warora 540 (later JSWMPL) | JSW Energy | medium (as T4's JSWMPL); current-owner basis |
| IBPIL – Utkal (Apr-23..Mar-24) | Ind-Barath Utkal 350 (later JSWEL(Utkal)) | JSW Energy | high |
| IBPIL – Tuticorin (P) | 300 MW, no generation (later OASPL) | Others – private | n/a |
| JITPL (Apr-23..Mar-24) | Derang 1,200 (later JIPL) | Jindal India (BC Jindal) | medium |
| SEPL (Apr-23..Apr-25) | Simhapuri 600 (later JPLS) | Jindal Power (JSPL) | **low** (as T4's JPLS) |
| SKS (Apr-23..Jul-25) | Binjkote 600 (later SEML) | Others – private | n/a (as T4) |
| K.B.U.N.L, NPGCL (to Mar-26) | Muzaffarpur 390, Nabinagar 1,980 (NTPC subsidiaries, merged into NTPC Ltd) | NTPC (parent) | high |

- Other unmapped private codes stay in "Others – private" under T4's default, e.g. TRNE, ADHUNIK, GIPCL, SEPCPPL, MCCPL, HMEL, OPG, IEPL, SPPL, ST-CMSECP, SCL, ACB and GPGSL (GVK).

## Things to know / gaps
- **Tata Power FY26 (35.3%) and 8MFY26 (42.0%) are depressed because Mundra UMPP (CGPL, 4,000 MW) reported 0 GWh from Aug-2025 to Mar-2026.**
  - Jul-25 was 106 GWh (3.6%). Generation resumed Apr-26.
  - Sub-Report 16 and Sub-Report 7 agree, and the Nov-26 report's last-year column also shows 0. This is the reported data, not a parse error.
  - Excluding CGPL, the Tata group's FY26 PLF can be rebuilt from `owner_detail_plf_FY24_FY26.csv`.
- **Current-owner basis inflates history for acquirers.** JSW Energy FY24 and FY25 include KSK Mahanadi (2,340 MW), acquired in FY25. Adani Power includes Mahan, Korba (Lanco Amarkantak) and Coastal Energen in all years. Vedanta includes Meenakshi. As-owned figures need acquisition dates, which were not verified here.
- **RattanIndia:** FY24 and FY25 include Sinnar (STPL, 1,350 MW, almost no generation). From FY26 only Amravati 1,350 MW is monitored.
- **SJVN Buxar:** 0 MW monitored in FY24 and FY25, so PLF is left blank.
- **Capacity:** CEA "monitored" capacity throughout. Long-outage removals follow CEA, e.g. 30-Apr-25.
