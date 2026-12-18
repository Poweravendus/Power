# s2data/B — Gas to power (PPAC) and coal stock at thermal plants (CEA)

Collected 18-Dec-2026. All figures are copied from official files saved in `raw/`; the only computed values are labelled "derived" in the `unit` column.

## Files
| File | Content |
|---|---|
| `gas_consumption_power_ppac.csv` | Natural gas consumption by the **Power** sector and by **all sectors (Total)**: Domestic / RLNG / Total, monthly Apr-2019 to Oct-2026, plus FY20–FY26 annual. MMSCM as published, plus MMSCMD derived (MMSCM ÷ days in the month or FY). Columns: date, metric, value, unit, source_url, sheet, source_updated |
| `coal_stock_cea_monthend.csv` | CEA Daily Coal Stock Report, all-India "Grand Total = A+B+C+D" row, for each month-end Mar-2022 to Nov-2026, plus 16-Dec-2026 (latest report in the same format). Columns: date (report date), target_month_end, metric, value, unit, source_url, note |
| `raw/` | Original PPAC xlsx and pdf files, and `raw/cea/d<date>.xlsx|pdf` (CEA daily reports) |
| `../scripts/gas.py`, `../scripts/coal.py` | Parsers (run with `python3 -I`) |

## 1. Natural gas to power — PPAC
**Sources**
- Historical (FY2015-16 to FY2025-26, monthly sheets for each FY plus an annual summary sheet "NG-H Sectoral", updated 23.04.2026): https://ppac.gov.in/uploads/page-images/1781859871_2_NG-H_Sectoral_Consumption.xlsx (link on https://ppac.gov.in/natural-gas/sectoral-consumption, "Historical")
- Current FY2026-27 (sheet NG-C-SC, Apr–Oct 2026 filled in): https://ppac.gov.in/uploads/page-images/1796111872_4_NG-C-Sectoral-Consumption.xlsx ("Current")
- Cross-check: PPAC Monthly Gas Report for Oct-2026, https://ppac.gov.in/download.php?file=rep_studies/1796112318_Monthly_Gas_Report_Oct_26_WebV.pdf. It gives Power FY25 = 8,892 and FY26 (P) = 7,960 MMSCM (−10.5%), Oct-25 = 534, Oct-26 = 730 (+36.7% YoY), Sep-26 = 919 MMSCM, and power's share of total consumption = 12.3% in Oct-26. These match the xlsx.

**Key numbers (Power sector, total = domestic + RLNG)**
| FY | MMSCM | MMSCMD (derived) | of which domestic MMSCMD | RLNG MMSCMD |
|---|---|---|---|---|
| FY20 | 11,080 | 30.3 | 20.6 | 9.7 |
| FY21 | 10,836 | 29.7 | 19.9 | 9.8 |
| FY22 | 10,157 | 27.8 | 20.5 | 7.3 |
| FY23 | 8,153 | 22.3 | 19.0 | 3.4 |
| FY24 | 9,083 | 24.8 | 17.8 | 7.0 |
| FY25 (P) | 8,892 | 24.4 | 16.8 | 7.6 |
| FY26 (P) | 7,960 | 21.8 | 15.2 | 6.6 |
| FY27 YTD Apr–Oct | 4,733 (vs 5,055 in Apr–Oct FY26, −6.4%) | 22.1 (vs 23.6) | | |

FY27 by month (MMSCMD, derived): Apr 20.8, May 20.7, Jun 21.4, Jul 19.6, Aug 18.4, Sep 30.6 (RLNG 16.8), Oct 23.5.
The monthly figures add up to the published annual figures for FY20–FY23.

**Caveats and gaps**
- **Nov-2026 has not been published yet.** On 18-Dec-2026 PPAC's latest gas data is for Oct-2026; the Nov-26 columns in the current file are empty.
- The FY27 sheet header says "Updated on 28.09.2026" but it contains Sep and Oct 2026 values. The **Aug-2026 values are round numbers** (Power 433 / 137 / 570, Total 2786 / 3071 / 5856.93), which looks like a placeholder or rounded provisional figure. Treat them as provisional.
- The **Sep-2026 spike** (919 MMSCM; RLNG 504) is as published and is confirmed by the Oct-26 Monthly Gas Report (Sep-26 = 919).
- FY25 and FY26 are labelled (P), provisional.
- Definitions change over time (from PPAC's notes): from FY2020-21, ONGC/OIL/DGH internal consumption is included, which covers captive power generation and supply to power houses. From FY2021-22, further internal-consumption items are included. GSPC's sector split and its domestic/RLNG split were estimated up to Dec-2022 and are actual reported figures from Jan-2023. So FY20 is not strictly comparable with later years.
- "Power" here means gas consumed or supplied by the companies that report to PPAC (ONGC, OIL, DGH, GAIL, GSPC, Torrent, Shell, BPCL, RIL, IOCL). It is not the CEA figure for gas used in generation.
- MMSCMD is derived (MMSCM ÷ calendar days). PPAC publishes MMSCM.

## 2. Coal stock at thermal power plants — CEA Daily Coal Stock Report
**Source:** CEA Fuel Management Division daily report, hosted on NPP. The landing page is https://cea.nic.in/reports/external/daily-coal?lang=en, which redirects to https://npp.gov.in/dailyCoalReports. Archived files follow a predictable URL pattern:
`https://npp.gov.in/public-reports/cea/daily/fuel/DD-MM-YYYY/dailyCoal1-YYYY-MM-DD.{xlsx|pdf}`
- Up to about mid-2024, and on some later dates, the report is an **xlsx**. From about Jun-2024 it is mainly a **pdf**. The exact file for each row is in the `source_url` column.
- Every target month-end has a report for that exact date (I checked both xlsx and pdf). Fallback PDFs (for example 29-Jun-2024) were downloaded but not used.

**Metrics (all-India Grand Total = A+B+C+D, i.e. domestic-coal plants, imported-coal plants, plants not in operation and washery-reject plants)**
- `coal_stock_total`, `coal_stock_domestic`, `coal_stock_imported` (MT): actual stock. The 31-Mar-2022 report has no domestic/import split.
- `normative_stock_requirement` (MT): the normative stock CEA requires at 85% PLF.
- `stock_pct_of_normative` (%): as printed by CEA.
- `days_of_stock_derived`: total stock ÷ "daily requirement @85% PLF". **The Grand Total row does not print a days-of-stock figure, so this is derived.** It is days at an 85% PLF burn rate, which is not the same as days at actual consumption.
- `normative_stock_days_weighted`: the "Normative Stock Reqd. (Days)" in the Grand Total row. This is blank for 31-Aug-2026, because that xlsx has no such column.
- `plants_critical_stock_count`: plants with stock below 25% of normative stock, under CEA's definition in these reports.
- Also included: monitored capacity (MW), tentative month-to-date PLF, receipt of the day and consumption of the day (MT/day).

**Key numbers (MT; days derived at 85% PLF)**
| Date | Stock | Normative | % of norm | Days | Critical plants |
|---|---|---|---|---|---|
| 30-Jun-22 | 26.5 | 67.0 | 40% | 9.6 | 87 |
| 30-Sep-22 | 26.1 | 51.4 | 51% | 9.4 | 77 |
| 31-Dec-22 | 32.3 | 59.7 | 54% | 11.6 | 65 |
| 31-Mar-23 | 37.0 | 67.5 | 55% | 13.3 | 51 |
| 30-Jun-23 | 35.9 | 67.6 | 53% | 12.9 | 61 |
| 30-Sep-23 | 23.5 | 51.4 | 46% | 8.4 | 61 |
| 31-Dec-23 | 35.0 | 59.9 | 58% | 12.5 | 31 |
| 31-Mar-24 | 50.7 | 69.3 | 73% | 17.7 | 17 |
| 30-Jun-24 | 46.9 | 70.6 | 66% | 16.1 | 26 |
| 30-Sep-24 | 36.9 | 53.7 | 68% | 12.7 | 29 |
| 31-Dec-24 | 45.2 | 62.4 | 72% | 15.6 | 28 |
| 31-Mar-25 | 58.1 | 72.1 | 80% | 19.6 | 23 |
| 30-Jun-25 | 61.7 | 72.3 | 85% | 20.6 | 14 |
| 30-Sep-25 | 45.8 | 55.7 | 82% | 15.2 | 18 |
| 31-Dec-25 | 53.5 | 65.7 | 81% | 17.5 | 15 |
| 31-Mar-26 | 59.3 | 75.0 | 79% | 19.2 | 20 |
| 30-Apr-26 | 53.7 | 75.0 | 71% | 17.4 | 23 |
| 31-May-26 | 49.2 | 75.3 | 65% | 15.9 | 22 |
| 30-Jun-26 | 44.1 | 75.8 | 58% | 14.2 | 32 |
| 31-Jul-26 | 38.0 | 64.0 | 59% | 12.2 | 31 |
| 31-Aug-26 | 29.1 | 60.9 | 48% | 9.3 | 51 |
| 30-Sep-26 | 21.3 | 57.9 | 36% | 6.8 | 84 |
| 31-Oct-26 | 20.3 | 61.2 | 33% | 6.5 | 86 |
| 30-Nov-26 | 25.7 | 64.3 | 40% | 8.2 | 74 |
| 16-Dec-26 | 28.1 | 67.4 | 41% | 9.0 | 63 |
The CSV also has Mar-2022 and every other month-end. The lowest point in the series is Apr-2022: 21.9 MT, 8.0 days, 104 critical plants.

**Caveats and gaps**
- **Super-critical count is not available for Apr-2022 to 16-Dec-2026.** Over this period the reports define only "critical" (stock below 25% of normative) and have no super-critical column. So the count is **not** comparable with the older days-based "critical (<7 days) / super-critical (<4 days)" figures that CEA used in 2021.
- **The format changed on 17-Dec-2026.** The 17-Dec-2026 report (raw/cea/d2026-12-17.pdf) uses a new layout ("Region-wise/All India total"). It shows total stock of 28.15 MT (indigenous 24.77 + import 3.38) at 225,188 MW, and it returns to days-based definitions: critical below 5 days (pithead) or 7 days (non-pithead), super-critical below 3 or 4 days. However, its requirement, normative and days columns are blank or zero and all counts show 0, so it is probably an incomplete first issue. It is **not** included in the CSV. Use 16-Dec-2026 as the latest consistent data point.
- The **normative stock norm is seasonal and has changed over time**. The weighted norm in the Grand Total row was about 24 days in Mar–Jun 2022 and about 18–24 days later, lower during the monsoon. So "% of normative" and the critical count move partly because the norm moves. Compare MT or derived days for a consistent series.
- The plant universe and capacity change over time (about 203 GW in 2022, about 225 GW in Dec-2026).
- PLF in the reports is the tentative month-to-date figure. Older xlsx files store it as a fraction; the CSV converts it to %.
