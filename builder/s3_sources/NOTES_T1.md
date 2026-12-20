# T1: Thermal capacity addition (target vs actual) and the coal under-construction pipeline

Collected 20-Dec-2026. Every number comes from a named official document (CEA or MoP) or from a named company or user deck. Nothing is estimated. A blank cell means the figure was not found.

- Raw downloads are in `raw/`: `raw/bs/` holds CEA Broad Status PDFs and text extracts for Mar/Apr of each year 2008-2026 plus Oct-2026, and `raw/adani/` holds two Adani decks.
- Build scripts are in `scripts/`.
- The prior agent's files in `s2data/C` were reused read-only: Executive Summary Oct-2026, Broad Status Oct-2026 and the LS Q783 compendium.

**CEA URLs.** They take the form `https://cea.nic.in/api/dashboardReports/download-pdf/en/<uuid>`. The listing page is https://cea.nic.in/reports/dashboardView?headingId=107&subHeadingId=1003&subSubHeadingId=10020&lang=en. Each page load issues new uuids, but older uuids still resolve. For example, Broad Status Oct-2026 opens under both the prior agent's `3605bdda-…` and today's `44e8b683-…`, and the two files are byte-identical. `raw/bs/uuids.txt` maps each issue to its uuid.

**Latest Broad Status.** The latest issue on the CEA site is **Oct-2026 (as on 31.10.2026)**. Nov-2026 had not been published as of 20-Dec-2026.

## Files
| File | Content |
|---|---|
| thermal_target_vs_actual_allindia.csv | FY08–FY27. Columns: CEA target, actual total (including additional units), actual against targeted units, Exec Summary target and achievement, dec25 deck values, and a match flag |
| thermal_target_vs_actual_ntpc.csv | FY08–FY27. NTPC group target and actual, split by against-target and additional units. Also standalone NTPC, NEEPCO, THDC and RGPPL (gas JV), the dec25 deck values and a flag with the explanation |
| ntpc_group_units_programme_FY08_FY27.csv | Unit-level rows behind the NTPC file: every NTPC/JV/NEEPCO/THDC unit in CEA's annual programme lists, with status and date |
| thermal_UC_units_CEA_Oct2026.csv | 67 UC units (51,780 MW), 9 NCLT-resolved units (4,845 MW) and 3 on-hold units (2,260 MW). Columns: agency, developer group, sector, state, LOA, original and anticipated trial run, FY, physical progress, cost, PPA text |
| thermal_UC_totals_CEA_Oct2026.csv | Totals by status, sector, developer, state and anticipated FY, reconciled to CEA's printed totals |
| reconciliation_adani.csv | Adani Sep-2026 locked-in list vs CEA vs GenCap slide 18, with PPA and tariff |
| reconciliation_ntpc.csv | NTPC: CEA UC vs GenCap (16.5 GW UC + 4.6 GW awarded) |
| reconciliation_jsw_torrent.csv | JSW and Torrent |

## 1. Target vs actual (MW)

### Source and method
- The source is the CEA *Broad Status of Thermal Power Projects*. Each issue carries a unit-wise "Thermal capacity addition target/achievement" table for each year.
- The tables used, by year:

  | Years | Issue | Sections and pages |
  |---|---|---|
  | FY08–FY13 | Apr-2013 | sec 2.0–3.0, pp.2–11 |
  | FY14–FY17 | Apr-2018 | sec 2.1–2.4, pp.4–9 |
  | FY18–FY21 | Apr-2021 | sec 2.6–2.9, pp.17–20 |
  | FY22 | Mar-2022 | sec d) and table 1.4 |
  | FY23 | Mar-2023 | table 1.1 |
  | FY24 | Mar-2024 | table 1.1 |
  | FY25 | Mar-2025 | table 1.1 |
  | FY26 | Mar-2026 | table 1.1 |
  | FY27 | Oct-2026 | table 1.1 and ES V(a) |

- Each CSV row carries its exact source URL.
- **Definitions:**
  - "Thermal" means coal, lignite and gas (diesel is included only where CEA lists it).
  - **Target** is CEA's annual programme as fixed at the start of the year: the RFD, mid-term or revised 12th Plan target.
  - **Actual total** is every unit CEA booked in the year, including "additional" units that were not in the target. This is the convention behind CEA's own totals, for example FY14 16,767 = 9,861 against target + 6,906 additional.
  - The against-target figure is given separately where CEA prints it.

### All-India results
| | FY08 | FY09 | FY10 | FY11 | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 | FY26 | FY27 (to 31-Oct) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Target | 12,704 | 9,304 | 10,359 | 17,793 | 13,611 | 15,154 | 15,234 | 14,988 | 17,346 | 13,441 | 11,366 | 7,266 | 10,296 | 10,591 | 10,285 | 6,350 | 14,700 | 15,360 | 12,860 | 7,300 |
| Actual | 6,620 | 2,485 | 9,106 | 11,251 | 19,079 | 20,122 | 16,767 | 20,830 | 22,461 | 11,551 | 8,710 | 5,782 | 6,765 | 4,926 | 4,485 | 1,460 | 5,404 | 4,530 | 9,470 | 3,730 |

- The target was missed in **14 of the 19 years FY08–FY26**. It was beaten only in FY12–FY16.
- The dec25 slide 20 text says "missed in 11 of the past 19 years". That contradicts the deck's own chart data, which also shows 14 misses.

### Conflicts within official sources
- **FY10 target:** 10,359 counts "assured" units only. CEA also prints 13,002 MW "assured + with efforts".
- **FY23 target:**
  - Broad Status gives 6,350.
  - The Apr-2022 tentative list gave 7,010.
  - Exec Summary Oct-2026 B-1(vii) gives 4,520.
- **FY24 actual:**
  - 5,404 gross: 5,040 against target + 364 additional.
  - The Exec Summary's 6,168 also counts 714 MW of existing CPP/IPP stations booked for the first time and a 50 MW uprate.
- **FY25 actual:**
  - 4,530 gross (Broad Status ES IV).
  - 4,100 against target.
  - 3,875 net of the Paguthan retirement (Exec Summary).
- **FY27 target:** 7,300 (Broad Status table 1.1, 10 units) vs 9,745 (Exec Summary).
  - Achievement to date is 3,730 MW: Apr–Oct 2026, unchanged through Nov-2026 according to the prior agent's Nov IC note.
  - That is 3,580 MW against target plus Nagai 150 MW additional.
- **FY11 sector split** differs between sections 1.6 and 2.3. The total is the same.

### dec25 deck vs official, all-India
- FY08–FY24 match exactly.
- **FY25:** the deck shows 2,840 as actual. The official figures are 4,530 gross, 4,100 against target and 3,875 net. I found no official source for 2,840.
- **FY26E:** the deck shows 9,940. The official final figure is 9,470.

### NTPC group
**Definition:** NTPC plus its coal JVs and subsidiaries as named in the CEA lists: NSPCL, APCPL, NTECL, KBUNL, BRBCL, NPGC, MUNL and PVUNL.
- NEEPCO and THDC have been NTPC subsidiaries since Mar-2020 and are shown in separate columns.
- RGPPL (Ratnagiri gas, FY08 740 MW) is also shown separately.

This is the definition the dec25 deck appears to use in most years: for example, FY08 3,160/1,000 includes NSPCL Bhilai. Official results:

| FY | Target | Actual total | Deck (target/actual) | Issue |
|---|---|---|---|---|
| FY08 | 3,160 | 1,000 | 3,160/1,000 | matches |
| FY09 | 2,160 | 750 | **2,285**/750 | Deck target is 125 MW too high; it looks like one NLC Barsingsar unit was included |
| FY10 | 1,240 | 1,240 | | |
| FY11 | 2,490 | 2,490 | | |
| FY12 | 1,820 | 2,820 | | |
| FY13 | 3,160 | 4,160 | | |
| FY14 | 1,660 | 1,660 | | |
| FY15 | 855 | 855 | **1,855/1,355** | Deck wrongly includes Tuticorin NTPL (an NLC–TANGEDCO JV) |
| FY16 | 945 | 1,660 | **1,006/1,695.6** | Deck adds NEEPCO |
| FY17 | 2,705 | **3,205** | 2,730.5/**1,680.5** | Deck adds NEEPCO 25.5 and omits 1,550 MW of NTPC additional units (Bongaigaon U2, Kudgi U2, Unchahar U6). CEA's central total is 3,230.5 |
| FY18 | 4,880 | 3,170 | | matches |
| FY19 | 2,760 | **1,960** | 2,760/**1,300** | Deck omits Solapur U2 660 MW |
| FY20 | 5,040 | 3,440 | | |
| FY21 | 5,290 | 3,580 | | |
| FY22 | 4,740 | 2,370 | | The target includes Rourkela NSPCL 250 MW (captive), as CEA's does |
| FY23 | 2,920 | 660 | | |
| FY24 | 2,920 | 2,920 | | |
| FY25 | **2,120** | 0 | **1,320**/0 | Deck switches to NTPC standalone and drops PVUNL Patratu U1 800 MW. THDC: target 1,320, actual 660 |
| FY26 | **2,920** | **2,120** | **1,320/1,320** | Deck again shows standalone only; the official group figures include PVUNL |
| FY27 to 31-Oct | 1,600 | 800 | | Patratu U2 done; U3 slipped to Apr-27 |

- The NTPC group missed its target in 10 of the 19 years FY08–FY26.
- **Quirk:** CEA's FY20 table prints Tanda U-1 with the date 28.09.2020 even though it sits inside the FY20 list. This looks like a typo; I kept it as printed.

## 2. CEA Broad Status Oct-2026, project-wise under construction (as on 31.10.2026)
**Source:** CEA Broad Status Oct-2026.
- Table 1.2 is on p.8.
- Table 1.3 is on pp.9–10.
- Exec Summary II–IV is on pp.5–6.
- Project pages are pp.11–85 and supply the PPA text.

**Reconciliation, exact to the MW:**
- The unit list sums to **51,780 MW across 35 projects and 67 units**.
  - Central 21,040 (13 projects, 27 units)
  - State 9,140 (10 projects, 13 units)
  - Private 21,600 (12 projects, 27 units)
- **NCLT-resolved (4,845 MW, 9 units, 5 projects; not in the 51,780):**

  | Project | MW | Acquirer / status |
  |---|---|---|
  | KSK Akaltara | 3x600 = 1,800 | JSW Energy, successful resolution applicant; revival by FY2029-30 |
  | SKS Binjkote | 2x300 = 600 | Sarda Energy |
  | Lanco Amarkantak | 2x660 = 1,320 | Adani; U3 Sep-2026, U4 Mar-2027 |
  | Athena Singhitarai | U2 600 | Vedanta |
  | Monnet Malibrahmani | U2 525 | Jindal Power |

  - Table 1.3 does not label the 4,845 MW as one group. I identified the 5 projects by matching them to the footnote's count of 5 projects, 9 units and 4,845 MW.
- **On hold (2,260 MW):** Uppur 2x800 and Ennore Exp 1x660, both TNPGCL.
- Table 1.3 also lists **21,380 MW of "on hold / not likely to be commissioned" legacy projects**: 24 projects and 48 units, including liquidations. That figure includes the NCLT-resolved units above. These rows are not transcribed unit-by-unit, apart from the NCLT ones.

**Developer totals (UC only):**
| Developer | MW |
|---|---|
| Adani Power (incl. Mahan Energen) | 17,600 |
| NTPC group | 15,720 |
| NLC | 2,400 |
| DVC | 2,920 |
| JSW | 1,600 |
| Torrent | 1,600 |
| M B Power / APPPL | 800 |
| State gencos | 9,140 |

**Year-wise schedule:**
- Exec Summary II's year-wise schedule (56,625) equals 51,780 + 4,845, which confirms that it includes the NCLT projects despite its footnote.
- The per-FY differences between that schedule and my UC-only list match the NCLT units' expected dates exactly (FY27 +1,845, i.e. Lanco 1,320 + Malibrahmani 525, and so on).
- **CEA internal inconsistency:** the Exec Summary III narrative says "12 projects (25 units, 19,720 MW) Central; 4 projects (4 units, 2,920 MW) State". The table beside it says 13 [27] 21,040 and 10 [13] 9,140. The narrative looks stale.

**Developer naming on Anuppur Ph-II:**
- Table 1.2 lists Anuppur Ph-II 800 MW under "M B Power".
- The index and project page list it under "APP Pvt. Ltd." (LOA 20-04-2026, PPA 800 MW with MPPMCL dated 27-01-2026).
- GenCap puts it under Adani. I did not verify who owns it.

**Projects awarded but not started:**
- No official project-wise list was found.
- MoP's answer to LS Unstarred Q783 (23.07.2026, p.24 of the MoP compendium, https://www.powermin.gov.in/static/uploads/2026/07/735ba31759c7c287608c26d5cafeca0c.pdf) gives only totals as of 30.06.2026:
  - 16,000 MW "contracts awarded and due for construction"
  - 22,760 MW identified
  - 47,545 MW under construction, including 4,845 MW stressed
- The RS Q.951 Annexure-III cited on GenCap slide 18 was not retrieved in this pass.

## 3. Reconciliations
### Adani
**The "11,720 MW under construction" figure:**
- I could not open the Nov-2026 deck, which was filed 17-Nov-2026 according to a third-party listing (2slides.com).
- That listing's text shows 23,720 MW locked-in and 14,640 MW of new PPAs. It does not show 11,720.
- My inference, from arithmetic only: 11,720 = Mahan Ph-II, Raipur Ph-II, Raigarh Ph-II, Mirzapur and Mahan Ph-III (5 x 1,600) + Korba Ph-II 1,320 + Anuppur 2,400. This is unconfirmed; please check against the deck.

**Adani Sep-2026 deck, slide 17 (https://nsearchives.nseindia.com/corporate/ADANIPOWER_07092026172530_APLInvestorPresentationpublicationUSD07092026.pdf):**
- It lists 14 rows that **sum to 25,320 MW, but the printed total is 23,720 MW**. This is an internal inconsistency of 1,600 MW. The PPAs signed total 13,320 MW.

**How the three sources line up:**
- **CEA** counts 17,600 MW of Adani UC. That figure covers 9 projects, Pirpainti, Korba Ph-III and Chapar included, because CEA lists any project with an LOA as UC.
- Lanco Amarkantak (Adani "Korba Ph-II", 1,320) is classed by CEA as NCLT-resolved, not UC.
- Kawai Ph-II, Kawai Ph-III and Raigarh Ph-III (4,800 MW) are **not in CEA's lists**. GenCap labels them "under construction".
- GenCap's 23,920 MW differs from both CEA and Adani:
  - Mahan Ph-II is shown as 3,200, which looks like Ph-II + Ph-III combined.
  - Anuppur is shown as 1,800, against 2,400 in CEA and 1,600 awarded by MPPMCL.
  - Anuppur Ph-II (800) is added, although CEA names the developer as M B Power.
  - Korba Ph-II carries a "~3.21" tariff, while Adani says that PPA is still in bidding.

**Tariffs:**
- Only Anuppur's Rs 5.838/kWh is confirmed, and only from Adani's own media release on the MPPMCL LoA of 11-Sep-2025 (800 + 800 MW greenshoe). That is a company source, not the tender authority.
- The other GenCap tariffs are carried over unverified: Mirzapur 5.383, Pirpainti 6.075, Raipur 4.08, Mahan ~4.78, Torrent ~4.22.

### NTPC
- CEA lists 15,720 MW of NTPC group UC.
- GenCap shows 16,520 MW. The 800 MW difference is Patratu U2, which was commissioned on 11-05-2026.
- GenCap's 4.6 GW of "awarded, no progress" projects do not appear in any CEA list: BRBCL Nabinagar-II, Jhabua-II, Lara-III, NSPCL Bhilai-II and Talcher-IV.
  - The only external trace is news reports (Jul-2026) of an L&T limited notice to proceed (LNTP) for Lara-III. That is not an official source.

### JSW and Torrent
- **JSW Salboni:** 1,600 MW UC, PPA with WBSEDCL signed 13-Mar-2025.
- **JSW Akaltara (ex-KSK):** JSW also has 1,800 MW of NCLT-resolved capacity, which is absent from GenCap.
- **Torrent Newzone (MP):** 1,600 MW UC. CEA prints the PPA date as 27-01-2026 but not the counterparty.

## Gaps
1. **Official project-wise tariffs:** none were collected from tender authorities (MPPMCL, UPPCL, BSPHCL, MSEDCL). All tariffs other than Anuppur come from GenCap.
2. **Adani Nov-2026 deck:** not retrieved. The 11,720 MW figure is unverified.
3. **Projects awarded but not started:** no official project-wise list was found.
4. **Per-unit commissioning dates:** CEA dates are commissioning or trial-run dates up to about FY23, and trial-run or CoD dates after that.
5. **dec25 embedded chart data:** the values in the CSVs were read through python-pptx `chart.plots`. The embedded xlsx was not opened separately.
