# s2data/D – Peak-hour generation mix & listed-company capacity (collected 18-Dec-2026)

Files
- `peak_generation_mix.csv`: official and secondary data points on the generation mix at peak and non-solar peak.
- `company_capacity.csv`: installed and under-construction capacity by fuel for 13 listed companies, with as-of date, URL and page for each row.
- `raw/`: downloads. `raw/gov/` holds the Lok Sabha PDF and text plus the PIB HTML. `raw/co/` holds NTPC web pages.

Script: `scratchpad/s2data/scripts/build_D.py`. Raw files were read with `python3 -I`.

## 1. Generation mix at evening (non-solar) peak: the daily series was NOT fetched

**What failed**
- Every Grid-India host failed from this machine:
  - grid-india.in, www., webapi., webcdn., report.
  - posoco.in, nldc.in
  - the RLDC sites
  - vidyutpravah.in, merit-india.in
- Failure modes:
  - TLS reset at handshake.
  - HTTP 503 upstream.
  - On WebFetch, report.grid-india.in did not resolve (outside the allowed network).
- The Wayback Machine CDX API first answered, then reset every connection. No archived PSP PDFs were retrieved.
- **Result:** the requested monthly series (Apr-2024 to Nov-2026, MW by source at the evening peak and the solar peak) is entirely BLANK.
- **To get it:**
  - Allow grid-india.in, webcdn.grid-india.in and report.grid-india.in in the session's network settings, or download the daily PSP PDFs from an Indian IP.
  - Then parse section "All India maximum demand met during the day / evening peak" and the "Generation at peak" table.

**Official data points found instead (all in the CSV)**
- **PIB, 28-Apr-2026 (PRID 2256313).** Source-wise MW at the all-time peak of 256,117 MW, 25-Apr-2026 15:38 (solar hours):
  - Thermal 174,565 (66.9%)
  - Gas 5,205
  - Hydro 11,422
  - Nuclear 6,293
  - Wind 4,897
  - Solar 56,204 (21.5%)
  - Storage (PSP+BESS) 201
  - Others 2,110
  - URL: https://pib.gov.in/PressReleasePage.aspx?PRID=2256313
- **Lok Sabha Starred Q.73, answered 23-Jul-2026, reply (i), PDF p.2.**
  - Maximum coal+lignite generation during non-solar peak demand hours was about 188.8 GW, around 75% of total generation of 251.4 GW.
  - The date of that peak is not stated (context is Apr–Jun 2026).
  - Same reply: peak of 270.8 GW in May 2026; record VRE of 103.7 GW (solar 75 + wind 28.7) in July 2026; gas below 2% of the generation basket.
  - URL: https://www.powermin.gov.in/static/uploads/2026/07/735ba31759c7c287608c26d5cafeca0c.pdf
- **PIB, 30-Mar-2026 (PRID 2246899).** About 10 GW of gas-based power contributes during non-solar hours in the high-demand summer months.
- **Down To Earth (secondary; cites Grid-India PSP 25.04.26), 25-Apr-2026 evening:**
  - Gas on bar rose from 4.9 to 9.1 GW (share 2% to 4%).
  - Hydro 11–12% from 6 pm.
  - Non-solar-peak shortage 4.2 GW (24-Apr: 5.4 GW).
  - No full MW split is given.

**Not found:** an official source-wise split for the May-2026 record (270.82 GW, 21-May-2026 15:45) or for any evening peak. Some secondary figures could not be verified at source, so they are NOT entered:
- Power Foundation of India: 241 GW non-solar peak at 22:39 on 25-Apr-2026. The PDF URL now returns an HTML shell.
- Down To Earth: coal at 184.9 GW in non-solar hours on an undated day.

## 2. Company capacity: sources and caveats

Primary sources are company investor presentations, results, exchange filings and annual reports, read via StockScans copies of the BSE filings (assets.stockscans.in/docs/...). The page number is the PDF page. BSE and NSE APIs were blocked (Akamai 403), so the original exchange URLs were not fetched.

**NTPC (group)**
- Source: ntpc.co.in "Installed Capacity" and "Future Capacity Additions" pages, last updated 17-Dec-2026.
- The group total of 91,673.99 MW matches the BSE disclosure of 12-Dec-2026.
- Operational:
  - Coal 67,364
  - Gas 6,511
  - Hydro 3,757
  - Solar 12,019.04
  - Wind 1,022.95
  - Storage 1,000
- Under construction:
  - Coal 17,320
  - Hydro 3,581
  - RE 15,829.71 (no solar/wind split)
- H1-end (30-Sep) total was 91,506 MW, per the Q2 call.

**NTPC Green Energy**
- 11,430.59 MW installed as of 12-Dec-2026.
- The solar/wind split was not found. The NTPC page's JV solar and wind figures include non-NGEL JVs (NEEPCO, THDC, GVREL), so NGEL's split cannot be derived from them.

**Adani Power** (Nov-2026 investor deck)
- 18,330 MW, made up of:
  - 18,290 MW coal across 13 assets, including Mutiara 1,200 MW held 49%
  - 40 MWp solar
- Under construction 11,720 MW, out of 23,720 MW locked-in.
- GVK's 330 MW Alaknanda hydro is pending acquisition.

**Adani Green** (30-Sep-2026)
- Operational:
  - Solar 14,550
  - Wind 2,947
  - Hybrid 3,266
  - Total 20,763 MW AC
  - BESS 6.63 GWh
- Under construction is stated only as "~5 GW RE + ~2 GWh BESS" (p.28) plus the 500 MW Chitravathi PSP. No precise MW split was found.

**Tata Power** (30-Sep-2026)
- The p.25 chart gives figures in GW to one decimal:
  - Thermal 8.8
  - Hydro 0.9
  - Solar 5.8
  - Wind 1.3
  - WHRS 0.6
- The p.70 plant list gives MW.
- Thermal figures are gross plant capacities, including JVs such as Prayagraj (20% effective).
- Under construction:
  - RE 4,891 MW
  - BESS 244 MW
  - PSP 2,800 MW
  - Bhutan hydro 1,725 MW (40% JV)

**JSW Energy** (Q2 FY27 deck)
- Installed 15,147 MW:
  - Thermal 5,958
  - Wind 3,125
  - Solar 2,426
  - Hybrid 1,857
  - Hydro 1,781
- Under construction 17,348 MW:
  - Thermal 5,000
  - Wind 2,545
  - Solar 3,254
  - Hybrid 4,549
  - This includes about 2 GW of group-captive capacity that is "under advanced discussion".
- Installed was 15,311 MW as of 07-Dec-2026.
- Operational BESS is not stated.

**Torrent Power** (30-Sep-2026)
- Installed 6,804 MWp:
  - Gas 2,730
  - Coal 1,762
  - Solar 1,137
  - Wind 921
  - Hybrid 254
- Under development:
  - Coal 1,600
  - Wind 1,329
  - PSP 3,000
- The solar (382) and hybrid (2,567) pipelines are DERIVED by subtraction.

**NHPC**
- The FY26 Annual Report (filed 05-Aug-2026) gives 9,332.90 MW consolidated, including RE of 565.78 MW. Hydro of 8,767.12 MW is derived.
- Subansiri Lower Unit 5 (+250 MW) was added on 23-Oct-2026.
- No Q2 FY27 investor presentation with a fuel table was found.
- Under construction is 9,204 MW across 17 projects (FY26 Annual Report), hydro and RE combined.

**SJVN**
- 21-Nov-2026 press release: 4,931.50 MW installed and 3,860.50 MW under construction.
- Coal is 1,320 (both Buxar units).
- Hydro of 1,972 MW comes from the Annual Report's station list.
- RE of 1,639.5 MW is DERIVED.
- The current under-construction split is not stated.

**NLC India** (Q2 FY27 deck, 20-Nov-2026)
- Thermal 6,620 MW, including JVs.
- Solar 1,733 and wind 51.
- RE under implementation or awarded is 5,420 MW plus 3,580 MWh.
- Thermal "upcoming" is 8,340 MW, of which only part is under construction (e.g. Odisha 3×800 awarded to BHEL). The deck does not split construction from planning.

**CESC** (Q2 FY27 deck)
- Coal 2,125 MW.
- RE about 1.8 GWp, including 1,411 MWp acquired in Aug-2026. No solar/wind split is given.
- RE under implementation 0.4 GWp; contracted RE 4.9 GWp.
- A pending acquisition of ReNew assets (filings of 20-Nov and 15-Dec-2026, e.g. ReNew Hans Urja 810 MWp) is not included.

**Reliance Power** (FY26 Annual Report)
- Coal 5,160, solar 140, wind 5.
- Awarded solar of 1,930 MW plus 1,390 MW of BESS. Construction status was not confirmed.
- No Q2 FY27 capacity update was found.

**ACME Solar** (Q2 FY27 deck)
- Operational 2,990 MW (solar 2,840, wind 150).
- Partially commissioned 1,920 MW.
- Under construction 3,460 MW.
- BESS commissioned about 5.2 GWh.

## Gaps
- The whole Grid-India daily PSP series for item 1.
- Fuel splits:
  - NGEL solar/wind
  - CESC RE solar/wind
  - Adani Green under-construction MW by type
  - NHPC and SJVN under construction by type
  - JSW operational BESS
  - NTPC RE under construction, solar vs wind
- NHPC and Reliance Power have no 30-Sep-2026 capacity statement. Their latest figures are from the FY26 Annual Reports plus later disclosed additions.
