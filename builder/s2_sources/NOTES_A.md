# s2data/A - Data notes (collected 18-Dec-2026)

All figures come straight from official PDFs or web tables. Nothing is estimated. Raw files are in `raw/`. Parser: `scripts/parse_ic.py`.

## 1. CEA Installed Capacity Report (monthly, utilities)
- Index page (the old `/installed-capacity-report/` URL now returns 404. The site was redesigned):
  https://cea.nic.in/reports/dashboardView?headingId=107&subHeadingId=1003&subSubHeadingId=10014&lang=en
- PDF URL pattern: `https://cea.nic.in/api/dashboardReports/download-pdf/en/<id>`. The month-to-id map is in `urls_ic.txt`. Key ids:
  - Mar-2025: d88d2a6b-37db-45cb-9deb-183470e42900
  - Mar-2026: dcb8eba3-930f-4a4e-9b86-3db5a0415279
  - Oct-2026: cc48447d-40d0-4f62-9a69-b84642859f2b
  - Nov-2026: 52ac2a3f-2bd5-471d-b2a0-ddd1c1463068
  - The Excel versions of Oct-26 and Nov-26 are saved as `raw/cea_ic/*.xlsx`.
- Table used: "ALL INDIA INSTALLED CAPACITY (IN MW) OF POWER STATIONS (UTILITIES)", the ALL INDIA block (State / Private / Central / Total rows). It is on p.3 of each PDF. RES breakup by type comes from the "*Break up of RES all India" footnote table on the same page.
- Files:
  - `cea_installed_capacity_sector_fuel.csv`: tidy (date, sector, fuel, MW, source_url). Covers every month from Mar-2025 to Nov-2026 (21 months).
  - `cea_sector_fuel_keymonths_wide.csv`: wide view for Mar-25, Mar-26, Oct-26 and Nov-26.
  - `cea_res_breakup_allindia.csv`: RES by type (SHP, wind, BM power/cogen, WtE, solar), All-India only. There is no sector split by type.
  - `cea_cod_list_FY26.txt` and `cea_cod_list_FY27_ytd_Nov26.txt`: CEA's lists of conventional (thermal, hydro, nuclear, PSP) units that declared COD. These are copied verbatim from the Mar-26 and Nov-26 reports.
- Cross-checks (all passed, tolerance 1 MW): Central + State + Private = All India for every fuel in every month. Coal + Lignite + Gas + Diesel = Thermal. Hydro + RES = Renewable total. Thermal + Nuclear + Renewable = Grand total. The RES type breakup sums to RES total in every month.

### Definitional caveats (CEA)
- **"Hydro" = large hydro > 25 MW, including pumped storage.** "RES*(MNRE)" = SHP (<=25 MW) + biomass/bagasse + WtE (including off-grid WtE) + solar + wind. **RES excludes large hydro.** "Renewable total" in the CSV = Hydro + RES.
- Solar includes ground-mounted, rooftop, the solar component of hybrids, and off-grid/KUSUM. Off-grid RES has been included since Aug-2021.
- Utilities only: **captive plants are excluded.**
- Long-outage capacity has been removed temporarily:
  - w.e.f. 30.04.2025: coal 2,825 MW, gas 4,400.84 MW and nuclear 100 MW. This is why gas falls from 24,533 MW in Mar-25 to about 20,132 MW in Apr-25.
  - w.e.f. 31.08.2026: coal & lignite 370 MW, gas 978.4 MW and diesel 300.861 MW.
  - These removals make apparent YoY changes in gas, diesel and coal smaller than actual commissioning less retirement.
- **The sector split of RES is labelled "provisional" by CEA, and it shows reclassification steps, not commissioning:**
  - Central RES jumps from 1,632 MW to 9,295 MW in Aug-2025. Private falls by about the same amount that month.
  - State RES jumps from 2,654 MW to 18,423 MW in Jan-2026. Private falls from 195,144 MW to 182,043 MW.
  - Central RES rises again to 13,181.29 MW in Mar-2026.
  - **From Mar-2026 to Nov-2026, Central RES is frozen at 13,181.29 MW and State RES is roughly flat (18,436 to 18,454 MW).** Practically all RES added in FY27 sits in Private.
  - Use the sector RES split for broad shares only. Do not use it for month-on-month additions by CPSUs such as NTPC Green or NHPC.
- In the Mar-2025 PDF, the note reads "RES (MNRE) as on 31.01.2025", but the breakup table header reads "as on 31.03.2025", and the total (172,368 MW) matches MNRE's Mar-25 figure. The note text looks stale.
- Footnote: "Allocation from central sector stations has been updated till 31.10.2026" (Nov-26 report).

### Key numbers (MW)
| | Mar-25 | Mar-26 | Oct-26 | Nov-26 |
|---|---|---|---|---|
| All-India total | 475,211.80 | 532,739.71 | 563,113.34 | 569,346.92 |
| Coal | 215,193.00 | 221,940.00 | 225,067.50 | 225,067.50 |
| Lignite | 6,620 | 6,620 | 6,370 | 6,370 |
| Gas | 24,533.26 | 20,122.42 | 19,144.02 | 19,144.02 |
| Diesel | 589.20 | 589.20 | 288.34 | 288.34 |
| Nuclear | 8,180 | 8,780 | 8,780 | 8,780 |
| Large hydro (incl. PSP) | 47,728.16 | 51,414.66 | 52,314.66 | 52,314.66 |
| RES (MNRE) | 172,368.18 | 223,273.43 | 251,148.81 | 257,382.39 |
| RES - Central | 1,632.30 | 13,181.29 | 13,181.29 | 13,181.29 |
| RES - State | 2,632.42 | 18,436.23 | 18,454.13 | 18,454.13 |
| RES - Private | 168,103.46 | 191,655.91 | 219,513.39 | 225,746.97 |
| Solar | 105,646.49 | 150,260.70 | 174,547.05 | 180,537.42 |
| Wind | 50,037.82 | 56,094.84 | 59,529.67 | 59,769.02 |

## 2. MNRE installed RE capacity (Oct-26 and Nov-26)
- The mnre.gov.in site is now a Next.js front end on a WordPress back end. The pages render client-side, so the data was pulled from the CMS JSON and the PDFs it links to:
  - **Physical Achievements** (cumulative as on 30.11.2026). Page: https://mnre.gov.in/documents/physical-achievements. Data: https://mnre.gov.in/cms/wp-json/post-page/documents?slug_name=physical-achievements (WP post 19679, saved as `raw/mnre/physical_achievements_doc_19679.html` and `raw/mnre/pa_api.json`). This table gives the solar split in GW only.
  - **State-wise (location-based) RE installed capacity as on 30.11.2026** (Total (MW) row): https://mnre.gov.in/static/uploads/2026/12/fb5e394bea3603090c0ab0d098e5d670.pdf. This is the source of the MW solar split.
  - Same report as on 31.10.2026: https://mnre.gov.in/static/uploads/2026/12/06c017ce83d81ddc72fcfd3dec90f0d3.pdf
  - Monthly Status of Non-Fossil Power Installed Capacity as on 31.10.2026: https://mnre.gov.in/static/uploads/2026/12/a0a2e020f72be9609cb406bf3bb8c09c.pdf. The Sep-26 edition is also saved. **No Nov-26 edition of this "Monthly Status" PDF was published as of 18-Dec-2026.** The Nov-26 figures come from the Physical Achievements web table and the Nov-26 state-wise PDF instead.
  - Also saved: Overall Pipeline Status up to 31.10.2026 (`raw/mnre/pipeline_2026-10.pdf`) and Share of RE/Nuclear/Thermal as on 31.10.2026. The URLs are in `mnre_urls.txt`.
- File: `mnre_re_installed.csv`. Checks passed: the solar sub-types sum to solar total; the bio items sum to bio total; the subtotal, total RE and total non-fossil all tie.
- **MNRE Nov-26 totals equal the CEA Nov-26 RES breakup to the second decimal** (257,382.39 MW; solar 180,537.42; wind 59,769.02). Oct-26 ties the same way.

| MW | 31-Oct-26 | 30-Nov-26 |
|---|---|---|
| Solar - ground-mounted | 127,330.66 | 129,635.30 |
| Solar - rooftop (incl. PM Surya Ghar) | 34,966.92 | 38,505.73 |
| Solar - hybrid (solar component) | 5,620.21 | 5,767.13 |
| Solar - off-grid / KUSUM Comp.B | 6,629.26 | 6,629.26 |
| Solar total | 174,547.05 | 180,537.42 |
| Wind | 59,529.67 | 59,769.02 |
| Biomass/bagasse cogen | 9,821.32 | 9,821.32 |
| Non-bagasse cogen | 1,047.85 | 1,047.85 |
| WtE (grid) | 324.24 | 324.24 |
| WtE (off-grid) | 689.42 | 693.28 |
| Small hydro | 5,189.26 | 5,189.26 |
| RE excl. large hydro | 251,148.81 | 257,382.39 |
| Large hydro (incl. 7,425.6 MW PSP) | 52,314.67 | 52,314.67 |
| Total RE | 303,463.48 | 309,697.06 |
| Nuclear | 8,780 | 8,780 |
| Total non-fossil | 312,243.48 | 318,477.06 |

- FY27 YTD additions (MNRE Physical Achievements, Apr to Nov-2026): solar 30,276.72 MW; wind 3,674.18 MW; total RE excl. large hydro 34,108.96 MW; large hydro 900 MW; total non-fossil 35,008.96 MW. Additions in Nov-26 alone: 6,233.58 MW, of which solar was 5,990.37 MW.
- Caveats:
  - MNRE "Large Hydro" equals CEA "Hydro" (52,314.66 vs 52,314.67 MW, a rounding difference) and includes 7,425.6 MW of PSP.
  - MNRE excludes 100 MW of long-outage nuclear (footnote).
  - The Physical Achievements web page has a copy-paste error: its column `data-th` attributes still say "December 2025". The column headers, which correctly say Nov-2026, were used.
  - The CEA ownership split (Central/State/Private) of RES is **not** published by MNRE. MNRE gives location (state) only.

## 3. Pumped storage (CEA "Status of Pumped Storage Development in India")
- Index: https://cea.nic.in/reports/dashboardView?headingId=107&subHeadingId=1003&subSubHeadingId=10039&lang=en
- Nov-2026 edition: https://cea.nic.in/api/dashboardReports/download-pdf/en/213edb2f-50a1-41b1-9e93-1afa02208c9a (p.1 summary, p.2-4 project lists)
- Mar-2026 edition: https://cea.nic.in/api/dashboardReports/download-pdf/en/d06dd86c-b261-46ca-9bf7-482a42b336f8
- Files:
  - `psp_summary_cea.csv`: summary by category, Nov-26 and Mar-26. Mar-26 does not split off-stream into open and closed loop. The "-" entries in the Mar-26 PDF are stored as 0.
  - `psp_projects_cea_nov2026.csv`: project list for in-operation (10), under construction (12) and DPR-concurred (8) projects. The S&I list (55 projects) was not transcribed. The project MW sum to the summary totals.
- Key figures, Nov-2026:
  - **In operation: 10 projects, 7,425.6 MW** (on-stream 8 / 4,845.6 MW; off-stream closed-loop 2 / 2,580 MW). The newest are Tehri PSP 4x250 MW (THDC; units commissioned Jun-25, Jul-25, Dec-25 and Apr-26) and Pinnapuram 1,680 MW (Greenko; Jun, Aug and Oct-2025).
  - **Under construction: 12 projects, 16,820 MW** (on-stream 3 / 3,850 MW; off-stream open 7 / 10,420 MW; off-stream closed 2 / 2,550 MW).
  - DPR concurred but not yet started: 8 projects, 10,400 MW.
  - Under S&I: 55 projects, 84,000 MW.
  - Potential: 351,272.6 MW.
- Mar-2026: in operation 10 projects, 7,175.6 MW (Tehri had 3 of 4 units running); under construction 12 projects, 16,120 MW.
- The PSP total of 7,425.6 MW matches the MNRE footnote "Large Hydro includes 7425.6 MW Pumped Storage". PSP is **inside** CEA/MNRE large hydro, not in RES.
- Caveats:
  - CEA lists Kadana and Sardar Sarovar as "in operation". Their pumping mode has historically had operational limits, and the report does not say whether they actually operate in pump mode.
  - Sector ownership of PSP is not tabulated. The developer is given per project.

## Not found / gaps
- CEA does not publish RES ownership by type (e.g. Central solar vs Private solar). Only total RES by sector is published, and it is provisional (see the caveats above).
- No MNRE "Monthly Status of Non-Fossil Power" PDF for Nov-2026 had been posted by 18-Dec-2026. The Nov-26 figures were taken from the Physical Achievements table and the state-wise Nov-26 PDF instead.
- Solar split as of Mar-2025 or Mar-2026 from MNRE was not pulled, because it was not needed for this task. The state-wise PDFs exist only from Aug-2026 in the new CMS.
