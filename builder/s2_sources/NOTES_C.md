# Section 2 supply data (C): thermal PAF/PLF, capacity additions and retirements, coal pipeline

Collected 18-Dec-2026. All figures come from official CEA, MoP or PIB documents. Nothing is estimated. Blank means not found.
Raw downloads are in `raw/` (CEA PDFs, text extracts, the monthly installed-capacity series). Build scripts are in `../scripts/`.
CEA report URLs use the pattern `https://cea.nic.in/api/dashboardReports/download-pdf/en/<uuid>`. Each CSV row has its exact URL.

## Files
| File | Content |
|---|---|
| thermal_PAF_PLF_annual.csv | PAF (CEA "Operating Availability"), forced outage %, planned maintenance % and PLF, by sector |
| installed_capacity_monthly_CEA.csv | All-India installed capacity by fuel, month-end, Mar-2019 to Nov-2026 (93 CEA monthly reports), plus conventional MW added, retired and uprated in each month |
| capacity_events_unit_level.csv | Every unit-level addition, retirement, uprate, derate, IPP/CPP reclassification and temporary removal booked in CEA's monthly IC report notes, Apr-2019 to Nov-2026 |
| capacity_events_by_fy_fuel.csv | The events above summed by FY, fuel and event type (gross additions and retirements by fuel) |
| capacity_reconciliation_by_fy.csv | Coal, lignite and gas bridge from opening IC through additions, retirements, reclassifications and temporary removals to closing IC, FY20 to FY27 YTD, with residuals |
| capacity_addition_programme_annual.csv | CEA programme "achievement" vs target by sector (Executive Summary Oct-2026) and gross thermal achievement (Broad Status Oct-2026) |
| capacity_retirements_annual.csv | CEA's official annual retired-capacity totals FY18 to FY26 and the plan-wise/fuel-wise summary |
| capacity_plans_pipeline.csv | Official coal-addition targets (80 GW, 97 GW, 105 GW), NEP 2031-32 capacity, thermal/hydro/PSP/nuclear under construction |

## 1. PAF, outages and PLF
- **Source for FY14 to FY18:** *CEA Review of Performance of Thermal Power Stations 2017-18* (uuid e911eca6-…).
  - All-India data is in the Overview table on p.III.
  - Sector data is in Section 5.3, p.5.4 (Operating Availability) and Section 2, p.2.6 (PLF).
  - It covers coal and lignite units of 25 MW and above.
  - CEA calls the metric "Operating Availability" and defines it as 100 − FO% − PM%. That is the PAF concept.
  - Operating availability: FY16 73.82%, FY17 71.16%, FY18 70.66%.
  - By sector in FY18: Central 83.54%, State 65.17%, Private 65.87%.
  - Forced outage in FY18 was 25.04%. CEA notes this figure includes reserve shutdown.
- **Gap: PAF for FY19 to FY26, FY27 YTD and monthly Apr-2025 to Nov-2026 was not found.**
  - CEA's current site lists annual Thermal Performance Reviews only up to 2017-18.
  - The old-site URLs (cea.nic.in/old/...thermal_review-YYYY.pdf) now return 404.
  - CEA Annual Reports FY19 to FY26, the Executive Summaries and the NPP monthly generation reports (18-column) give PLF but not PAF.
  - NPP publishes daily outage and "Region-wise Availability (MW)" reports (npp.gov.in/publishedReports). Monthly availability could in principle be computed from them, but that would be a derived figure, not a published one, so I did not compute it.
  - Possible next sources:
    - NTPC investor decks, which report NTPC's own PAF only.
    - CERC normative availability data.
    - A Parliament question that asks for PAF specifically. None was found in searches.
- **PLF for FY19 to FY26:** taken from the "Sector-wise Generation and PLF" table in each CEA Annual Report (section 10.2, or 3.2 in AR 2020-21).
  - All-India: FY19 61.07, FY20 55.99, FY21 54.51, FY22 58.87, FY23 64.15, FY24 69.09, FY25 69.45, FY26 65.18.
  - Caveat on FY26: AR 2025-26 gives 65.18%. A search snippet attributed 65.57% to an MoP "Power Sector at a Glance" table, but I could not open that page (it is rendered by JavaScript) and have not used it.
  - Private sector is split into IPP and Utility, as CEA reports it.
  - FY16 to FY18 PLF comes from the Thermal Performance Review. The FY18 overview says 60.72 on one line and 59.22 in the reviewed-units table. I used 59.22, the reviewed-units basis.

## 2. Capacity addition and retirement
- **Primary source:** CEA monthly "All India Installed Capacity" reports, one per month from Apr-2019 to Nov-2026. Listing page: https://cea.nic.in/reports/dashboardView?headingId=107&subHeadingId=1003&subSubHeadingId=10014&lang=en
  - The notes on page 1 of each report list MW added, MW retired and MW uprated, with unit names.
  - The March 2024, 2025 and 2026 reports and the Nov-2026 report also list all projects commissioned or declaring CoD in the FY.
  - I transcribed every unit event into `capacity_events_unit_level.csv`.
  - The resulting bridge reconciles to CEA's month-end coal, lignite and gas totals with zero residual in FY20 to FY24.
  - Exceptions:
    - FY25 coal has +63.5 MW unexplained. It is in the Dec-2024 report: coal rose 1,383.5 MW against 1,320 MW of booked additions.
    - FY26 has −12 MW coal and −10 MW gas. The Nov-2025 report attributes these to "Minor updations … in capacity of a few HEPs and TPPs".
    - FY27 YTD shows −120 MW coal and −250 MW lignite. Together these are the 370 MW of "Coal & Lignite" capacity temporarily removed on 31.08.2026. CEA does not split that 370 MW by fuel; the 120/250 split is implied by the fuel totals.
- **Gross coal additions** (new units only, sums of listed units). The FY20 to FY23 totals match CEA's Executive Summary thermal achievement; the FY26 and FY27 YTD totals match its coal-only achievement.

  | FY | Coal additions (MW) | Other additions | Notes |
  |---|---|---|---|
  | FY20 | 6,265 | lignite 500 | |
  | FY21 | 4,390 | lignite 500, gas 36 | |
  | FY22 | 4,485 | | |
  | FY23 | 1,460 | | |
  | FY24 | 5,190 | gas 214 | Also +714 MW existing CPP/IPP stations included for the first time and +50 MW uprate. CEA's 6,168 MW "achievement" counts these. |
  | FY25 | 4,160 | gas 370 | CEA's Executive Summary shows thermal FY25 as 3,875 MW. That is net of the 655 MW Paguthan retirement; private sector shows −595. |
  | FY26 | 9,470 | | |
  | FY27 YTD (Apr to Nov-26) | 3,730 | | 6 coal units; no thermal added in Oct or Nov |

- **Retirements:** official totals are in CEA Annual Report 2025-26, section 2.6, p.20.
  - FY18 2,550.38, FY19 2,409, FY20 2,462.92, FY21 797.5, FY22 1,604.5, FY23 356, FY24 220, FY25 875, FY26 830 MW.
  - My unit-level fuel split matches these totals exactly:

    | FY | Coal | Lignite | Gas | Diesel |
    |---|---|---|---|---|
    | FY20 | 2,185 | 150 | | 127.9 |
    | FY21 | 240 | 490 | 67.5 | |
    | FY22 | 1,580 | | 24.5 | |
    | FY23 | 304 | | 52 | |
    | FY24 | 220 | | | |
    | FY25 | | | 875 (GMR Kakinada 220, Paguthan 655) | |
    | FY26 | 830 (Satpura 6 to 9) | | | |

  - FY27 YTD retirements booked: coal 502.5 (Ramagundam-B 62.5, Tanda St-I 440) and gas 383 (Pampore 175, Godavari 208). Both gas plants had already been temporarily removed, so CEA did not deduct them again.
  - Reclassifications that are not retirements: in FY22, 1,500 MW of coal (Sterlite 600, JSW Ratnagiri 900) was moved from IPP to captive (CPP) and dropped from utility installed capacity.
- **Apr-2025 drop in gas (~5 GW) and coal (~2.5 GW): official explanation found.**
  - Source: CEA IC report for 30.04.2025 (uuid 4cbc61ac-…), note on p.1: "Coal based Capacity of 2825 MW, Gas based Capacity of 4400.84 MW and Nuclear Capacity of 100 MW, which is under outage for very long time, have been removed temporarily w.e.f. 30.04.2025. Whenever, any generating unit, out of these, starts generating again shall intimate OPM division of CEA, then that unit shall be added back."
  - Gas: 24,533.26 MW in Mar-25 to 20,132.42 MW in Apr-25, a fall of exactly 4,400.84 MW. Measured from Feb-25 (25,188.26 MW) the fall is 5,055.84 MW, because it also includes the Paguthan CCPP retirement (655 MW, w.e.f. 27.03.2025).
  - Coal: 215,193 MW to 212,718 MW, a fall of 2,475 MW. That is −2,825 temporarily removed plus 350 MW of JSW Utkal U1 added (CoD 01.04.2025).
  - So the drop is an administrative removal of long-outage (stranded) capacity, not retirement or derating. It is reversible.
  - Later reports:
    - The May-2025 report retired Satpura 6 to 9 (830 MW) out of the removed pool and restated the coal figure as 1,995 MW. Reports from Aug-2026 onward again quote "2825 MW … w.e.f. 30.04.2025", so the wording is inconsistent.
    - A second removal on 31.08.2026 took out 370 MW coal and lignite, 978.4 MW gas and 300.861 MW diesel.
  - CEA does not publish the unit list for the removed capacity.
- **Programme achievement** comes from CEA Executive Summary Oct-2026, Section B pp.12 to 13.
  - In that table "Thermal" means coal, lignite and gas.
  - Its sector sums are sometimes internally inconsistent, for example the RE rows for FY21 and FY22. They are recorded as printed.
  - Broad Status Oct-2026 (Exec Summary IV) gives gross thermal achievement: FY22 4,485, FY23 1,460, FY24 5,404, FY25 4,530, FY26 9,470.
- **FY27 targets** differ by source: the Executive Summary gives 9,745 MW thermal, while Broad Status table 1.1 targets 7,300 MW (10 units).

## 3. Coal plans and pipeline
- **NEP 2022-32 (Generation), notified 31-May-2023** (PIB 1928750):
  - Likely coal installed capacity of 259,643 MW in 2031-32 and 235,133 MW in 2026-27.
  - Coal PLF of about 58.7% in 2031-32.
- **80 GW target:**
  - PIB 22-Nov-2023 (PRID 1978680): "government's decision to add 80 GW thermal power capacity by the year 2031-32". The Minister said "at least 80,000 MW … till 2031-32".
  - PIB 05-Aug-2024 (PRID 2041641): "Government of India proposes to set up an additional minimum 80 GW coal-based capacity by 2031-32". Required coal and lignite capacity is 283 GW in 2032, against 217.5 GW at the time.
- **Superseded by 97 GW:** PIB 09-Feb-2026 (PRID 2225430): about 3,07,000 MW needed by 2034-35, so "additional minimum 97,000 MW".
- **Latest, 105 GW:** Lok Sabha Unstarred Q.783, 23.07.2026 (MoP compendium PDF, p.24): about 3,15,000 MW needed by 2035-36, so "additional minimum 1,05,000 MW". As of 30.06.2026:
  - 21,080 MW commissioned since Apr-2023
  - 47,545 MW under construction (including 4,845 MW stressed)
  - 16,000 MW awarded
  - 22,760 MW identified
- **Thermal under construction:** CEA Broad Status Report Oct-2026 (as on 31.10.2026), Exec Summary III.
  - 51,780 MW across 35 projects and 67 units, all supercritical or USC: Central 21,040, State 9,140, Private 21,600.
  - Excluded: 4,845 MW of NCLT-resolved projects and 2,260 MW on hold (Uppur, Ennore Exp).
  - The tentative schedule by FY sums to 56,625 MW, which equals 51,780 + 4,845, even though the footnote says the NCLT projects are excluded. Flagged.
- **Hydro under construction:** CEA "Hydro Electric Projects under Execution" for 2026-06. The file is an xlsx even though it is served from a PDF link.
  - Conventional hydro (>25 MW): 13,373.5 MW across 29 projects.
  - Pumped storage: 15,870 MW across 11 PSPs.
  - Both match the Lok Sabha answer of 23.07.2026 (as on 30.06.2026). No later issue is on the CEA site.

## Gaps and caveats
1. There is no official PAF after FY18, annual or monthly. The PAF rows for FY19 onward are left blank.
2. CEA's IC reports book units in the month CEA receives the information, not by CoD. For example, North Karanpura U3 had CoD 14.04.2025 but was booked in Jun-2025, and Kashipur Ph-II was booked in Jul-2023. Since 2023 the reports use CoD, while earlier years and the CEA "programme" used commissioning or trial operation. FY splits can therefore differ slightly from other sources.
3. CEA's installed capacity includes the allocated shares of central and joint plants within state totals. The all-India totals are unaffected.
4. Fuel tags on unit events are my transcription from CEA plant names (TPS/TPP/STPP = coal, CCPP/GT/GPS = gas, HPS/HEP/PSP = hydro). Each one is confirmed by month-on-month changes in CEA's fuel totals.
5. RE additions in the Executive Summary are MNRE-reported net figures.
