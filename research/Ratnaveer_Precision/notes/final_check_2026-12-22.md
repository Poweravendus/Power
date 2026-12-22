# Ratnaveer: final check (22-Dec-2026)

Done by the same analyst who built the work, acting as a sceptical reviewer (no separate reviewer was available in this session).

## Model (RATNAVEER_Model_v1.xlsx)
- Recalculated with LibreOffice: 0 formula errors (1,020 formulas).
- Balance-sheet check 0 in all years FY24-FY30E; cash check 0 in FY27E-FY30E; FY26 quarters sum to the audited year (revenue and PAT, 0); H1FY27A + H2FY27E = FY27E (0).
- Segments sum to revenue by construction (SS + CCL = total).
- Rating rule applied on the target: 27x x Rs.17.58 = Rs.475, +15.3% on Rs.411.65 = BUY (threshold 15%). Flagged everywhere as "BUY by the rule, only just".
- EV/EBITDA targets use net debt at the previous year end (FY28E for FY29E) and 87.73 mn diluted shares (incl. 3.80 mn warrants at Rs.159, whose cash is in FY28E).
- EPS uses weighted shares (77.8 / 86.4 / 87.7 / 87.7 mn FY27E-FY30E); history EPS ties to the reported Rs.7.61 / 9.31 / 11.11 (rounding under Rs.0.01).

## History spot-checks against source documents (29 items, all tie exactly)
| Item | Model | Source |
|---|---|---|
| Revenue FY24 / FY25 / FY26, Rs. mn | 5,953.79 / 8,918.78 / 10,687.36 | AR24 p.97; AR26 p.165 |
| PBT FY24 / FY25 / FY26 | 390.93 / 606.53 / 759.79 | same |
| PAT FY24 / FY25 / FY26 | 310.50 / 468.15 / 643.05 | same |
| Total assets FY24 / FY25 / FY26 | 5,160.88 / 7,462.62 / 12,616.11 | AR25 p.108; AR26 p.164 |
| FY26 inventory / receivables / payables | 2,894.44 / 1,746.48 / 2,223.76 | AR26 p.164 |
| FY26 borrowings | 485.68 + 2,864.08 | AR26 p.164 |
| FY26 CFO less interest paid | -481.60 - 204.89 | AR26 p.166-167 |
| FY26 equity raised | 2,351.18 | AR26 p.167 |
| FY26 net worth | 6,692.41 | AR26 p.164 |
| FY25 / FY26 tonnes | 35,173 / 45,571 | LOF p.31 |
| FY26 R&D capitalised | 568.17 | AR26 p.207 |
| Q4FY26 / Q1FY27 / Q2FY27 PAT | 170.33 / 182.37 / 240.71 | PPT Q1FY27 p.9; results Q2FY27 p.10 |
| Q2FY27 revenue | 3,872.37 | results Q2FY27 p.10 |
| EPS FY24 / FY25 / FY26 | 7.61 / 9.31 / 11.11 | AR P&L |

## Note (Ratnaveer_Note_v1.docx, 5 pages)
- All tables and most numbers are generated from the model and qfm_sensitivities.json.
- Hand-typed figures re-checked: Rs.800 crore equity raised (135.2 + 65.1 + 29.0 + 185.5 + 54.6 + 330.0 = 799.4); Rs.184 crore cumulative PAT FY24-H1FY27; R&D = 75% of FY26 PBT (56.8 / 76.0); FY26 PAT with R&D expensed about Rs.29 crore (model row 88); receivables +166%; supplier advances 3.2x; revenue +80% in two years; exports 5.2% FY26 and 3.7% H1FY27; trailing EPS Rs.9.08 (45x); CMP needs FY29E EPS Rs.15.2 at 27x (13% below our Rs.17.58); management CCL case EPS Rs.56.1 (CMP 7x).
- Rendered to PDF and every page checked: no tables split across pages, chart readable, no near-empty pages.
- No em-dashes or rupee symbols in the note, the notes or the scripts.

## Fixed during the check
- Earnings-call page references corrected (Q2FY27 call p.11 for subsidy and term-loan statements; Q2FY26 call p.6 and p.11; Q4FY26 call pages added).
- A sensitivity that removed R&D capitalisation without moving the cost into the P&L (it raised EPS, which is wrong) was deleted; the R&D effect is shown instead through the adjusted-EPS memo.
- Peer-table label for Ratnaveer changed to "FY26A EPS, EBITDA, book" (it is not diluted EPS).
- Negative numbers in note tables shown in brackets.

## Not verified / limits
- **CMP:** Rs.411.65 is the intraday price at the 20% lower circuit on 22-Dec-2026 (Screener; Bajaj Finserv and Groww show the same lower-circuit level). Use the Bloomberg close. At the prior close (Rs.514.55) the target is 8% below the price.
- **Reason for the 22-Dec fall:** not found in filings or news.
- **CCL industry data:** laminate price rises (Kingboard, IPCA "300%") come from trade press via web search, not primary sources; Kaynes' laminate approval is from secondary reports; ECMS subsidy terms not checked.
- **Q1FY27 transcript:** not on BSE; used PPT and press coverage instead.
- **Product revenue and capacity:** company disclosures conflict (AR26 vs LOF vs Infomerics); we used the LOF tables.
- **Peer multiples:** StockScans trailing figures, 22-Dec-2026; replace with Bloomberg.
- **Revolver interest:** not charged (avoids a circular reference); the revolver is at most Rs.54 crore; charging 8% on it would cut FY29E EPS by about Rs.0.16 (about Rs.4 on the target).
- **No separate reviewer:** the final check was done by the builder.
