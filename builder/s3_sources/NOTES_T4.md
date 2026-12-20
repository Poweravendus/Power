# T4 – Coal+lignite and gas capacity by player (30-Nov-2026), station PLF, gas PLF by sector

Collected 20-Dec-2026. Every number comes from a CEA/NPP file saved in `raw/`. Nothing is estimated. Derived figures are sums or ratios of source figures, and the method for each is given below. Scripts are in `scripts/`. The owner mapping is in `ref/owner_map.csv`.

## Sources
1. **CEA Installed Capacity Report, Nov-2026 (as on 30.11.2026)**. Excel version, reused read-only from s2data/A: `../../s2data/A/raw/cea_ic/IC_52ac2a3f-2bd5-471d-b2a0-ddd1c1463068.xlsx`. The PDF is at https://cea.nic.in/api/dashboardReports/download-pdf/en/52ac2a3f-2bd5-471d-b2a0-ddd1c1463068. Sheet "IC" holds the All-India block and the region and state blocks. The same report is also on NPP: https://npp.gov.in/public-reports/cea/monthly/installcap/2026/NOV/capacity1-2026-11.pdf
   - **The report has no entity-wise breakdown of central-sector capacity (NTPC, DVC, NLC and so on) and no station-wise annex.** It gives only Central, State and Private totals by region and state. Entity and station data therefore come from source 2.
2. **CEA OPM Division monthly generation report ("18-column actual"), published on NPP**. The report index is https://npp.gov.in/publishedReports. The URL pattern is `https://npp.gov.in/public-reports/cea/monthly/generation/18_col_act/<YYYY>/<MON>/18_col_act-<n>_<YYYY>-<MON>.(xls|pdf)`. For sub-reports 1–3 there is an extra `/` before the year.
   - **Sub-Report 16** ("Region wise, State wise and Station wise Detail") is the main source. Each station appears under its location state and sector, followed by a subtotal row for the owning utility code and its fuel (COAL / NATURAL GAS / DIESEL / HYDRO / NUCLEAR). For each station it gives monitored capacity (MW), generation for the month and Apr–month (GWh) against programme and the previous year, and PLF (%) for the month and the year to date.
   - The Nov-2026 file is `raw/npp_gen/2026-11/r16.xls`, and Apr–Oct 2026 are in `raw/npp_gen/2026-<MON>/r16.xls`. All 20 sub-reports for Nov-26 are saved as xls and pdf.
   - Sub-Reports 5, 6 and 7 (central thermal by entity, state thermal by utility, and private thermal by utility) were used as checks. Sub-Reports 17–20 (gas/liquid: All-India, Central, State, Private) were used for gas PLF.
   - The NPP form page `monthlyGenerationReportsAct` (POST) redirects to the home page. The static file URLs work.
3. **Gas PLF by sector**: Sub-Reports 17, 18, 19 and 20 for **March** of each year from 2012 to 2026 (the April–March year-to-date columns = the full FY), plus Nov-2026 (FY27 YTD). The PDFs are in `raw/npp_gen/gas_mar/`. The NPP archive goes back to Mar-2011. Before 2020 only PDFs exist; xls returns 404.

## Output files
| file | content |
|---|---|
| `owner_capacity_coal_gas_nov2026.csv` | **Main table.** Sector × owner group: coal, lignite, coal+lignite, gas and diesel MW; share of the All-India coal+lignite and gas totals; Apr–Nov-26 generation and PLF; Nov-26 PLF; mapping confidence. |
| `thermal_stations_nov2026.csv` | 280 thermal stations (coal, lignite, gas, diesel) as of 30-Nov-26. Columns: utility code, owner group, location state, fuel class, capacity, generation and PLF (month and YTD, actual and previous year), source URL. |
| `thermal_stations_monthly_Apr-Nov2026.csv` | The same layout for each month from Apr to Nov 2026, including monthly PLF by station. |
| `owner_monthly_plf_Apr-Nov2026.csv` | Month × sector × owner group × fuel family (coal+lignite, gas): month-end capacity, generation and PLF, plus `ALL <sector>` and `ALL INDIA` rows. |
| `cea_ic_statewise_thermal_nov2026.csv` | Tidy version of the IC report state blocks: state × sector (State / Private / Central) × fuel (Coal / Lignite / Gas / Diesel). **This is on an allocation basis; see the caveat below.** |
| `state_sector_ic_vs_station_location_nov2026.csv` | Compares the IC state-sector figures with the capacity of state-genco stations physically located in each state. |
| `gas_plf_by_sector_FY12_FY27YTD.csv` | Gas/liquid PLF, generation, target and monitored capacity at end-March, for Central, State, Private and All India, FY12–FY26 plus FY27 YTD (Apr–Nov-26). |
| `gencap_deck_crosscheck.csv` | Our figures next to the GenCap deck's May-26 player numbers (read from the slide images, approximate), with notes on narrow and broad definitions. |
| `stations_r16_2026-MM.csv` | Full parse of Sub-Report 16 for each month, including hydro and nuclear. |
| `raw_state_blocks_nov26.csv` | Raw parse of the IC Excel region and state blocks. |

## Reconciliation (all checks pass)
- Station sums from Sub-Report 16 for Nov-26 equal the CEA IC Nov-26 ALL INDIA block for every sector and fuel:
  - Central: coal 74,930 | lignite 3,640 | gas 7,237.91
  - State: coal 77,045 | lignite 900 | gas 6,497.60 (IC 6,497.605) | diesel 216.35
  - Private: coal 73,092.51 (IC 73,092.5) | lignite 1,830 | gas 5,408.50 | diesel 71.99
  - **Coal+lignite total 231,437.51 MW** against IC 231,437.5. **Gas total 19,144.02 MW** against IC 19,144.019.
- Sub-Report 16 labels lignite stations "COAL". I identified lignite stations by name and confirmed the split against IC lignite totals for each sector:
  - Central (NLC, 3,640): Neyveli TPS-II, TPS-II Exp, Ext and New; Barsingsar.
  - State (900): Akrimota 250, Kutch Lignite 150, Bhavnagar CFBC 500.
  - Private (1,830): Jalipa Kapurdi 1,080, Surat Lignite (GIPCL) 500, Neyveli TPS(Z) ST-CMS 250.
  - CEA classifies GIPCL as private.
- Aggregate PLF method: generation summed, divided by capacity-hours implied by each station's own CEA PLF (gen ÷ PLF). Where a station's PLF or generation is 0, month-end capacity × hours is used instead. The results reproduce CEA's published figures:
  - Utility YTD PLF: ADANI 71.13, JPL 90.63, CGPL 70.00, JSWEL 63.87, UPRVUNL 60.13, DVC 71.33, SEIL 80.32 (Sub-Reports 5–7).
  - All-India coal+lignite Nov-26 PLF 64.85% = Sub-Report 4 "TOTAL THERMAL" 64.85.
  - Gas Nov-26 PLF: All India 8.68, Central 10.64, State 12.14, Private 1.90 = Sub-Reports 17–20.
- Gas FY files: Central + State + Private capacity and generation equal Sub-Report 17's ALL INDIA figure for every FY (difference ≤ 0.01).

## Key results (30-Nov-2026, MW; share = % of All-India coal+lignite 231,437.5)
Central 78,570, of which:
- NTPC parent 54,750 (23.7%)
- NTPC JVs/subsidiaries 9,340 (4.0%): APCPL 1,500; BRBCL 1,000; MUNPL 1,320; NSPCL 500; NTECL 1,500; Jhabua 600; PVUNL 1,600; THDC Khurja 1,320
- NLC incl. JVs 6,620 (2.9%): NLC lignite 3,640; NTPL 1,000; NUPPL Ghatampur 1,980
- DVC 6,540 (2.8%)
- SJVN Buxar 1,320

State 77,945, by genco:
- MAHAGENCO 10,200; UPRVUNL 9,115; RVUNL 7,580; TSGENCO 7,180 (+SCCL 1,200); APGENCO+APPDCL 6,610
- TANGEDCO 5,780; GSECL 5,160 (+GMDC 250); KPCL+RPCL 5,020; WBPDCL 4,920 (+DPL 550); MPPGCL 4,570
- CSPGCL 2,840; HPGCL 2,510; PSPCL 2,300; OPGC 1,740; TVNL 420

Private 74,922.5:
- Adani Power group 15,410 = CEA "ADANI" code 12,410 + Mahan 1,200 + Korba/Lanco Amarkantak 600 + Coastal Energen 1,200 (the last is low confidence)
- Tata Power 6,040 (CGPL 4,000, Trombay 750, Jojobera 240, Maithon 1,050), plus Prayagraj (Resurgent, Tata Power owns 26%) 1,980
- Reliance Power 5,760 (Sasan 3,960, Rosa 1,200, Butibori 600 flagged)
- JSW Energy 5,280 (Ratnagiri 300, Torangallu 860, Barmer 1,080, Mahanadi 1,800, Wardha Warora 540, Utkal 700)
- Vedanta 4,780 (TSPL 1,980, BALCO 600, Vedanta 1,200, Meenakshi 1,000)
- Jindal Power 4,000 (Tamnar+OPJ 3,400; Simhapuri 600 flagged)
- Sembcorp 2,640; Bajaj (Lalitpur+BEPL) 2,430; CESC group 2,085; JPVL 1,820; GMR 1,650; RKM 1,440; Nabha 1,400; RattanIndia 1,350; Jhajjar 1,320; MB Power 1,250
- 1,200 each: DB Power, Essar Salaya, IL&FS TN, Jindal India (Derang), Lanco Anpara
- HNPC 1,040; AEML Dahanu 500; Torrent (coal) 362; others 6,385.5

Gas 19,144:
- Central: NTPC parent 4,017 (21.0%); NTPC subsidiaries 2,494 (RGPPL 1,967 + NEEPCO 527); OTPC 727
- Private: Torrent 2,730 (14.3%); GMR 1,138 (Rajahmundry 768 + Vemagiri 370); Tata (Trombay) 180; others 1,361 (Sravanthi 439, Kondapalli Extn 366, PPN 330.5, Gama 225)
- State: Delhi IPGCL/PPCL 2,010; GSECL 969; GPPCL Pipavav 702; MAHAGENCO Uran 672; RVUNL 601; TANGEDCO 394; KPCL 370; GSEG 351; APGCL 291; TSECL 105; Puducherry 32.5

Gas PLF (FY, All India): FY12 59.9 | FY13 40.3 | FY14 24.9 | FY15 20.8 | FY16 22.5 | FY17 22.5 | FY18 22.9 | FY19 22.9 | FY20 22.2 | FY21 23.3 | FY22 16.5 | FY23 11.0 | FY24 14.3 | FY25 14.5 | FY26 14.8 | FY27 YTD (Apr–Nov) 16.8.

## Caveats and gaps
- **Ownership mapping is my attribution, not CEA's.** CEA gives only the legal-entity utility code. Group mapping for the codes is in `ref/owner_map.csv`, with a confidence level and a note for each. These ones change the headline figures and **need verification before publication**:
  - ESSARPMPL (Mahan) → Adani: medium confidence
  - LANCO (Pathadi/Korba) → Adani: medium confidence
  - MPGL (Coastal Energen) → Adani: **low** confidence
  - VIP (Butibori) → left under Reliance Power, **low** confidence (an Adani acquisition was reported)
  - JPLS (Simhapuri) → Jindal Power: **low** confidence, inferred only from the code
  - JSWMPL also covers Wardha Warora 540 MW: this follows the CEA code
  - PPGCL → "Tata Power (Resurgent)", kept separate because Tata Power holds only 26%
  - MEL → Vedanta
  - SEML (Binjkote 600) is left in "Others – private"; owner not verified
  - Acquisitions after mid-2026 could not be checked from these sources.
- **The IC report's state blocks are on a beneficiary/allocation basis, not a location or genco-ownership basis.** Example: Telangana state-sector coal is 9,380 in the IC report, but state stations located in Telangana total 8,380. The 1,000 MW difference is CSPGCL Marwa, which is counted under Telangana and removed from Chhattisgarh (1,840 against 2,840 located). Delhi gas 300 MW is allocated to Haryana and Punjab, 150 each. For genco market share, use the station-based owner file, not the IC state blocks.
- Capacity is CEA "monitored" utility capacity. It **excludes long-outage capacity that CEA removed** (2,825 MW coal and 4,400.84 MW gas from 30-Apr-25; 370 MW coal/lignite and 978.4 MW gas from 31-Aug-26). 31 thermal stations appear with 0 MW monitored capacity (e.g. Rithala, Kondapalli St-1/3, GVK Jegurupadu, Lanco Babandh, Lanco Vidarbha, Nasik (P), Titagarh, Ramagundem-B, Rourkela PP-II Exp, Pathadi St-II). Some are long-outage removals and some are retired or not yet commissioned; CEA does not say which in this report. See the rows with cap_MW 0 in thermal_stations_nov2026.csv. Captive plants are excluded. Adani Godda (1,600 MW, export to Bangladesh) does **not** appear in the CEA utility list, so it is not counted.
- Malibrahmani TPP (JPL) is listed with a FY27 target but 0 MW monitored capacity at Nov-26.
- "Gas" covers gas and liquid-fuel stations (for example RGCCPP Kayamkulam on naphtha), following CEA's IC "Gas" column.
- The GenCap deck's May-26 figures differ in several places (UPRVUNL 6,800 against 9,115; TSGENCO 5,800 against 7,180; NLC 1,200 against 3,640; NTPC JVs 13,000 against 9,340 coal). They appear to use older data or different perimeters. See `gencap_deck_crosscheck.csv`. Tata (8,200), Reliance (Sasan+Rosa 5,160) and Sembcorp (2,640) agree closely.
- Gas PLF for FY12–FY19 comes from PDFs only, parsed from the total rows. FY20 onwards also have xls. The FY figures use end-March monitored capacity, as CEA does. CEA's own PLF denominators allow for in-year capacity changes.
- Not collected: station-wise data before Apr-2026; coal PLF by sector for FY12–FY26. Sub-Report 4 for March of each year contains it if needed.
