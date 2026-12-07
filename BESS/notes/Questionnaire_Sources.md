# India BESS Expert-Call Questionnaire: Sources (backup, not for circulation)

Every number in the questionnaire, by question, with where it came from.
Status: **Verified** = checked against the source text; **Secondary** = from a secondary report, not checked against the primary document.

## Topic 1: Battery Ecosystem and Market (Q1-Q6)

| Q | Figure | Source | Status |
|---|---|---|---|
| Q1 | ~13.5 GWh added in FY27 YTD; ~16.9 GWh installed at 2-Dec-26 | India BESS Database & Model (`BESS/India_BESS_Database_Model.xlsx`, sheet BESS Estimates, row 35: FY26A 3,352 MWh, FY27YTD 16,935 MWh) | Verified (our model) |
| Q1 | CEA requirement ~208 GWh by FY30 (34.7 FY27, 236.2 FY32; 333.9 high-RE) | CEA National Electricity Plan 2022-32; CEA Optimal Generation Mix 2029-30 (sheet CEA in model) | Verified (as entered in model) |
| Q2 | ~131 GWh awarded since FY24 (FY24 17.4, FY25 29.9, FY26 55.3, FY27 YTD 28.5) | Our database (Historical Analysis sheet) | Verified (our model) |
| Ex.1 | Installed capacity vs CEA chart | `chart_1.py` reading the model | Verified |

## Topic 2: Prices and Tenders (Q7-Q12)

| Q | Figure | Source | Status |
|---|---|---|---|
| Q7 / Ex.2 | Lithium carbonate 2025 low ~$8.3k/t (23-Jun-25), peak ~$29.2k/t (12-May-26), latest ~$12.8k/t (7-Dec-26) | Bloomberg, L4CNMJGO Index (China lithium carbonate 99.5% DEL), user's workbook Battery_Metals_Price.xlsx; daily series saved to `data/lithium_carbonate_daily.csv` | Verified (data) |
| Q9 / Ex.3 | 2-hour tariffs: GUVNL Mar-24 Rs.4.50 lakh/MW/month; APTRANSCO Nov-25 Rs.1.59 (capacity-weighted; lowest bid 1.48); recent awards Rs.2.31-2.39 (GUVNL Aug-26, SJVN Sep-26, MSEDCL Sep-26) | `BESS/source/Renewable_All_Bids_Master.xlsx`, sheet ALL Schemes-Final; extracted by `extract_topic2.py` to `data/bess_2h_tariffs.csv` | Verified (our database) |
| Ex.3 | Outliers to be aware of: PSPCL May-26 Rs.3.41, CESC Apr-26 Rs.3.26 (both 2-hour) | Same | Verified |

Background only (not cited in the questionnaire, licensed for internal use): BNEF, *Lithium-Ion Batteries: State of the Industry 2026* (2-Nov-26); BNEF, *Battery Metals Monthly* (18-Nov-26); BNEF Summit Shanghai, *What's Driving China's Energy Storage Growth?* (1-Dec-26).

## Topic 3: Imports under MOOWR (Q13-Q16)

| Q | Figure / claim | Source | Status |
|---|---|---|---|
| Q13 | MOOWR for BESS under review after MoP meeting with industry, 24-Apr-26; MoP to take up with CBIC/DoR | [Minutes of MoP meeting with BESS industry (EQ Mag)](https://www.eqmagpro.com/minutes-of-the-meeting-with-bess-industry-representatives-held-under-the-chairmanship-of-additional-secretary-rr-reg-eq/); [A2Z Taxcorp](https://a2ztaxcorp.net/long-term-customs-duty-deferment-for-bess-imports-may-challenge-make-in-india-push/) | Secondary; no final decision found as of Dec-26 |
| Q13 | MOOWR withdrawn for solar power generation effective 17-Dec-24; litigation ongoing (Delhi HC quashed 2022 instruction; SC admitted appeal; AP HC Nov/Dec-26) | [PSU Watch](https://psuwatch.com/newsupdates/cbic-rescinds-deferred-payment-of-customs-duty-benefit-available-to-solar-power-companies); [Consultancy Counsel](https://www.consultancycounsel.com/post/the-sun-sets-on-duty-free-solar-imports-analyzing-the-policy-shift); [TaxGuru (SC)](https://taxguru.in/custom-duty/sc-grants-leave-against-delhi-hc-ruling-solar-moowr-benefits.html); [SCC Online (AP HC)](https://www.scconline.com/blog/post/2026/12/03/quashed-cbic-instruction-cannot-bar-solar-project-licences-ap-hc/) | Secondary |
| Q14 | BCD on grid-scale BESS (8507 60 00) 10% concessional vs 20% tariff rate; Notification 45/2025-Customs (24-Oct-25) S.No.325; CBIC Circular 45/2026-Customs (9-Oct-26) | [TaxGuru (reproduces circular)](https://taxguru.in/custom-duty/cbic-clarifies-10-percent-customs-duty-industrial-bess-power-bank-exclusion-circular-no-45-2026-customs.html); [Negup Energy](https://negupenergy.com/india-bess-customs-duty-2026/); [LJY Energy](https://ljyenergy.com/india-lifepo4-battery-import-duty-compliance-guide/) | Verified (3 sources agree; circular text reproduced) |
| Q14 | SWS 10% of BCD; IGST 18% (Notification 9/2025-Integrated Tax (Rate), S.No.480) | [LJY Energy](https://ljyenergy.com/india-lifepo4-battery-import-duty-compliance-guide/) only | Secondary (single source) |
| Note | Whether IGST is recoverable for a BESS project (exempt electricity vs taxable capacity service) is unresolved; no source addresses it. Duty-stack exhibit dropped for this reason. | - | Open |
| Background | Industry estimate: MOOWR gives imported systems a 15-20% cost advantage; IESA letter to CBIC 3-Apr-26 | [A2Z Taxcorp](https://a2ztaxcorp.net/long-term-customs-duty-deferment-for-bess-imports-may-challenge-make-in-india-push/); [Consultancy Counsel](https://www.consultancycounsel.com/post/moowr-benefits-bess-projects) | Secondary |
| Background | 20% domestic content (by project cost) for VGF-supported BESS, from ~Dec-25; a 40% figure for a newer scheme is unverified | [Energy-Storage.news](https://www.energy-storage.news/india-introduces-20-domestic-content-rule-for-viability-gap-funding-of-battery-storage/); [TESAS](https://tesas.co.in/blog/india-central-bess-policy-nov-2026.html) | Secondary (40% unverified) |

## Topic 4: Chinese Export-Rebate Phase-Out (Q17-Q20)

| Q | Figure / claim | Source | Status |
|---|---|---|---|
| Q17 | Battery export VAT rebate: 13% to 9% from Dec-24; 9% to 6% from 1-Apr-26; 0% from 1-Jan-27 (MoF/STA announcement, Jan-26); rate set by customs declaration date | [Caixin](https://www.caixinglobal.com/2026-01-10/china-to-eliminate-export-tax-rebates-for-solar-and-batteries-by-2027-102402312.html); [HSF Kramer](https://www.hsfkramer.com/notes/energy/2026-posts/china-to-cut-export-tax-rebates); [ESS News](https://www.ess-news.com/2026/01/09/battery-export-costs-set-to-rise-as-china-cuts-vat-rebates/); [Zeroline](https://zerolineai.com/guides/china-battery-export-tax-rebate-2027/) | Secondary (consistent across sources; official notice not retrieved). The 13% to 9% Dec-24 step is from memory of the Nov-24 MoF announcement, consistent with the 9% starting rate in these sources. |
| Background | Price impact estimates: storage batteries +2-4% after Apr-26 cut, +6-9% after full removal (Roland Berger); ~10% effective cost hike for a 9% rebate loss (SEKO) | [ESS News](https://www.ess-news.com/2026/01/09/battery-export-costs-set-to-rise-as-china-cuts-vat-rebates/); [SEKO Logistics](https://www.sekologistics.com/en/resource-hub/news/china-export-tax-rebate-changes-2026-complete-supply-chain-planning-guide-for-importers-and-exporters/) | Secondary |
| Background | Exporters testing pricing power; buyers accept increases when all suppliers move | [Jiemian](https://en.jiemian.com/article/14014040.html) | Secondary |
| Background | Expected front-loading before cuts; no confirmed Nov-Dec-26 shipment data found | [Benchmark](https://source.benchmarkminerals.com/article/how-will-chinas-vat-rebate-changes-affect-the-battery-market); [MarketScreener](https://in.marketscreener.com/news/lithium-soars-as-china-to-revoke-battery-export-tax-rebates-ce7e58dadd8df024) | Secondary |
| Background | Rationale: curb export price discounting, reduce trade-retaliation risk | [VATCalc](https://www.vatcalc.com/china/china-vat-credits-cut-to-prevent-battery-price-dumping-and-trade-retaliation/); [Caixin (Jul-26)](https://www.caixinglobal.com/2026-07-17/in-depth-china-rethinks-the-tax-rebates-that-drove-its-export-machine-102465308.html) | Secondary |

## Topic 5: Indigenous BESS Supply Chain (Q21-Q24)

Asked from the power-sector (buyer) side only. Company-level progress of cell makers (Exide, Amara Raja, Ola Electric, Reliance, Tata Agratas and others) is left to the auto team; to be flagged in the cover email.

| Q | Figure / claim | Source | Status |
|---|---|---|---|
| Q24 | 20% domestic content (by project cost) required for VGF-supported BESS, including indigenous EMS; MoP directive ~Dec-25 | [Energy-Storage.news](https://www.energy-storage.news/india-introduces-20-domestic-content-rule-for-viability-gap-funding-of-battery-storage/); [Leolus Energy](https://leolusenergy.com/blog/bess-vgf-domestic-content-india) | Secondary |
