# CEA under-construction RE projects - source notes (compiled 20-Dec-2026)

## Report used
- **CEA, Renewable Project Monitoring (RPM) Division - "Quarterly Report on Under-construction Renewable Energy Projects", September-2026 (as on 30-Sep-2026)**, 94 pages.
  - URL: https://cea.nic.in/api/dashboardReports/download-pdf/en/c922e4eb-d555-4056-afe0-a8ca82278141
  - Listing page: https://cea.nic.in/reports/dashboardView?headingId=107&subHeadingId=1002&subSubHeadingId=10025&title=Under-construction%20Renewable%20Energy%20Projects&lang=en
  - Latest edition on the site as of 20-Dec-2026. The December-2026 edition is not out yet; past editions appeared roughly 1-2 months after quarter end.
- Published **quarterly** (Mar/Jun/Sep/Dec). PDF only; no Excel download on the listing.
- Contents: preface totals; state-wise summary (Hybrid/Solar/Wind); CPSU (NTPC/SJVN/NHPC/DVC) sub-tables (pp. 2-12, duplicated in the main table); **main project-wise table "Under-construction RE Capacity All across the Country including CPSUs under MoP and SECI under MNRE" (pp. 13-93, 600 rows)**. Columns: bidding agency/project, SPV/developer, location, type (Solar/Wind/Hybrid only), awarded MW, commissioned MW, UC MW, scheduled COD/connectivity start date, anticipated COD (sometimes split by capacity).
- **Project-wise anticipated dates are given**: 544 of 600 rows have a date that can be parsed. The other 56 rows (11,639 MW) say "Under development", "PPA pending", "X days after connectivity operationalisation", "litigation", or are blank (rows 505-515 have no date).

## Scope (as the report states)
- RE excluding large hydro. Ground-mounted utility-scale projects: "mostly contains information of Solar Projects which have capacity equal to 25 MW or above". **Excludes rooftop grid-connected and off-grid solar.**
- Coverage: SECI, CPSUs (NTPC, NHDC, SJVN, NHPC, THDC, DVC), state agencies (AP, Assam, Bihar, CG, Delhi, GJ, JH, HP, KA, KL, MH, MP, UP, OD, RJ, TN), solar parks/UMREPPs, plus CEA e-Gen portal data.
- Some C&I/captive/merchant projects are included (e.g. Jindal C&I, Aditya Birla captive, "Merchant", "Exchange" rows), but the table does not try to cover all C&I/open access.
- Types are only Solar/Wind/Hybrid. FDRE/RTC/peak/BESS-linked projects are listed under those types. The `subtype_flags` column is my keyword match on the project text, not a CEA category.
- Odd entries: 32 Tata Power/TP Saurya rows (between sl 561 and 597) show "Applied" instead of an MW figure. Some solar-park rows have UC = 0 with "Under development". Rows 236-238 (Ayana, REMCL) are sub-site rows with no capacity.

## Printed totals vs my sum (MW)
| | Solar | Wind | Hybrid | Total |
|---|---|---|---|---|
| CEA printed (preface and state summary) | 86,920.367 | 28,864.1 | 24,744.685 | 140,529.152 |
| CEA column total at end of main table | | | | 140,529.2 (awarded 159,345.1; commissioned 14,412.03) |
| Sum of my 600-row list | 88,435.367 | 28,864.1 | 25,389.685 | 142,689.152 |
| Difference | +1,515 | 0 | +645 | +2,160 |

- Hybrid +645 is exactly sl 232 (Project Nine/REMCL). Its UC cell reads "100 Solar / 545 Wind" (text), and I summed it to 645. CEA's total evidently excludes this text cell.
- Solar +1,515 equals exactly the UC MW of sl 526 (GIPCL RE Park Ph-III, 575), 527 (Radhanesada Ph-II, 700) and 531 (Omkareshwar floating, 240). These are "Under development" park rows. This match is my inference and is not stated by CEA.
- Rows where the printed numbers don't add up (UC > awarded − commissioned): sl 131 ReNew Shakti Six (1,000 awarded / 415 commissioned / 1,000 UC), sl 600 Tata Hingoli (200/100/200), sl 102, 361, 373, 451. They are kept as printed.

## Anticipated COD buckets (from my list; for each row I used the latest date in the anticipated-COD cell)
See summary.csv section B. Headline: FY27 Dec-26 to Mar-27 = 42,827.5 MW; Oct-Nov-26 = 10,394.9 MW; already past due (date on or before 30-Sep-26) = 3,305 MW; FY28 = 52,868.3 MW; FY29 = 12,227 MW; FY30 = 6,827 MW; FY31 = 1,700 MW; FY32+ = 900 MW; no date = 11,639.4 MW. Seven rows (5,938 MW) give several dates by tranche; they are bucketed on the last date.

## Editions found (2025-2026). All are PDFs, downloaded to raw/
| Edition | As on | Printed UC total MW (Solar / Wind / Hybrid) | URL |
|---|---|---|---|
| Sep-2026 | 30-Sep-26 | 140,529.152 (86,920.367 / 28,864.1 / 24,744.685) | https://cea.nic.in/api/dashboardReports/download-pdf/en/c922e4eb-d555-4056-afe0-a8ca82278141 |
| Jun-2026 | 30-Jun-26 | 150,965.575 (93,435.79 / 31,580.7 / 25,891.585) | https://cea.nic.in/api/dashboardReports/download-pdf/en/0d478973-82ff-49e7-925e-9081658667a3 |
| Mar-2026 | 31-Mar-26 | 138,320.685 (90,039.9 / 29,281.9 / 18,998.885) | https://cea.nic.in/api/dashboardReports/download-pdf/en/5e0c2f2b-e069-482d-9b9c-f92863fd91c8 |
| Dec-2025 | 31-Dec-25 | 148,366.785 (100,653.16 / 24,427.3 / 23,286.325) | https://cea.nic.in/api/dashboardReports/download-pdf/en/3a284b34-c007-4fa4-b543-402b8ae60323 |
| Sep-2025 | 30-Sep-25 | 148,116.815 (93,707.76 / 26,273.4 / 28,135.655) | https://cea.nic.in/api/dashboardReports/download-pdf/en/6ae53404-2740-4d2c-84c0-627a8cadec19 |
| Jun-2025 | 30-Jun-25 | 142,771.075 (85,315.445 / 27,776.6 / 29,679.03) | https://cea.nic.in/api/dashboardReports/download-pdf/en/939bb6e9-b8f2-41c4-8ecb-a15a8f005436 |
| Mar-2025 | 31-Mar-25 | ~145 GW (~79 / ~27 / ~39 GW, rounded in preface) | https://cea.nic.in/api/dashboardReports/download-pdf/en/e711a7aa-1d1b-4ced-a2da-3e02e1e87683 |
Installed RE (excl. large hydro) cited in the prefaces: 172.37 GW (Mar-25), 178.81 (Jun-25), 197.19 (Sep-25), 207.093 (Dec-25), 223.27 (Mar-26), 236.52 (Jun-26), 247.18 GW (Sep-26).
Only the Sep-2026 edition was parsed project by project. The others are raw PDF/txt in raw/ and can be parsed with the same script (scripts/parse_uc.py, scripts/post.py) if needed.

## MNRE / GoI pipeline figures (official, for context; different scope from CEA)
- MNRE Annual Report 2025-26 (https://mnre.gov.in/static/uploads/2026/10/dddd221c6d2f2bb411584c5624c71c4e.pdf), as on 31-12-2025:
  - Solar: 132.85 GW installed. "Around 128.36 GW is under implementation and 46.93 GW of solar/hybrid/RTC/FDRE projects are under tendering stage."
  - Wind: 54.51 GW commissioned; 30.04 GW under implementation; 1.8 GW ongoing bids.
  - MNRE's "under implementation" (~158 GW for solar/hybrid plus wind) is broader than CEA's UC list (148.4 GW on 31-Dec-25). MNRE's figure includes awarded/LoA projects that may not have started construction, and also rooftop/KUSUM.
- PIB (MoP, Rajya Sabha reply, 09-Mar-2026, PRID 2236994): "As of January 2026, the RE Capacity commissioned is around 263 GW. For integration of about 207 GW of upcoming Wind and Solar generation capacity, ISTS network is under various stages of implementation."
- PIB (MoP, Rajya Sabha reply, 16-Mar-2026, PRID 2240737): BESS VGF-I 13.22 GWh under implementation; VGF-II 30 GWh approved June 2025.
- Not verified (from search snippets only, sources not opened): Lok Sabha reply / MNRE, as on 28-02-2025: 214.68 GW installed, 175.89 GW under implementation, 70.21 GW tendered; Rajya Sabha reply, 31-12-2024: 209.44 GW installed, ~167.21 GW under implementation, 79.27 GW tendered.
- The MNRE "Physical Progress" page (mnre.gov.in/en/physical-progress) renders with JavaScript and could not be read with curl. No later (Jun-Dec 2026) MNRE under-implementation/tendered figure was found.

## Method notes
- Parsing: pdfplumber word coordinates. Columns come from the header cell rectangles and rows from the shaded Sl-no cell rectangles; a row that runs onto the next page is merged. All 600 serial numbers were captured with no gaps or duplicates.
- `state` is derived from the location text, including obvious district/abbreviation mappings (e.g. Bikaner→Rajasthan, KN→Karnataka). Multi-state hybrids list all states. 15 rows are blank ("Various locations"/"Yet to be finalized"/"Ramgarh").
- `offtake_or_scheme` is a keyword match on the first column (bidding agency/scheme). It is blank where the column gives only a developer or project name (~74 GW). This is not complete offtake data.
- `storage_MWh` is filled only where "MWh" appears in the project text, so it is mostly the tender size, not project-level storage.
