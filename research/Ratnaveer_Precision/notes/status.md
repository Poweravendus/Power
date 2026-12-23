# Ratnaveer Precision Engineering: status

## 22-Dec-2026: v1 (full run on our proposed assumptions; investor new to the sector)
- **Model:** RATNAVEER_Model_v1.xlsx (FinSumm, Assumptions, Financials, Qtrly, Valuation), built by scripts/build_model_v1.py. Two businesses: stainless steel (tonnes x Rs./kg) and copper clad laminates (lines x sheets x utilisation x Rs./sheet).
- **Note:** Ratnaveer_Note_v1.docx (5 pages, 13 sections incl. Products, Value Chain, Moat, "what is priced in", price chart since listing), built by scripts/build_note_v1.py.
- **Notes:** evidence.md (red flags with pages), brief.md (sector explained from basics), assumptions_proposed.md (not yet agreed), questions_for_management.md (21 questions, ranked), qfm_sensitivities.json, final_check_2026-12-22.md; price, P/E and Screener data files.
- **Result:**
  - FY27E-FY29E revenue Rs.1,335 / 1,748 / 2,326 crore;
  - EBITDA margin 9.9% / 10.7% / 12.2%;
  - EPS Rs.9.87 / 10.88 / 17.58 (R&D expensed: Rs.4.62 / 5.87 / 12.43).
- **Target:** 27x FY29E EPS (plain average of six SS tube and long-product peers) = Rs.475, +15% on Rs.411.65 (22-Dec, lower circuit): BUY by the rule, by 0.3 points.
- **Cross-checks:** own 3-year median P/E 19.3x = Rs.339 (SELL); R&D expensed Rs.336 (SELL); 16x EV/EBITDA Rs.500; 2.8x book Rs.450.
- **Sensitivities (target):** CCL one-year delay Rs.323; CCL fails Rs.236; Rs.947/sheet Rs.387; 10% CCL margin Rs.385; SS margin -1 point Rs.432; management CCL case Rs.1,514; management everything Rs.1,697.
- **Main red flags:** R&D capitalisation of raw material (75% of FY26 PBT); negative CFO with receivables +166% and supplier advances 3x; Rs.800 crore equity raised in three years; guidance re-set upwards within days; promoter took warrants at Rs.143-159 but skipped the rights at Rs.264; speculative trading and a 20% fall on 22-Dec with no news.

## Decisions (22-Dec-2026, ours, for the investor to review)
- Used consolidated numbers; FY24 from AR25 comparatives.
- Used the LOF capacity and product tables where company sources conflict.
- Kept R&D capitalisation in reported earnings (peer P/Es are on reported earnings) but show adjusted EPS beside it.
- Diluted share count (87.73 mn) for per-share values.

## Open
- The investor to set the multiple (27x peer average vs 19.3x own median) and decide how to treat capitalised R&D.
- Bloomberg CMP and peer multiples; the reason for the 22-Dec fall.
- Management answers on CCL customers, price per sheet, line dates and the R&D asset.

## 22-Dec-2026: v2
- The investor asked whether we were too conservative and told us to choose the best base.
- We moved the CCL base about halfway to management on price, utilisation and margin, and kept the delays.
- Fixed: no interest was charged on the revolver.
- Files:
  - RATNAVEER_Model_v2.xlsx (scripts/build_model_v2.py, 0 formula errors, checks 0);
  - Ratnaveer_Note_v2.docx (scripts/build_note_v2.py, 5 pages, checked);
  - sensitivities re-run (notes/qfm_sensitivities.json; v1 kept as qfm_sensitivities_v1.json).
  - v1 files are kept unchanged.
- Target Rs.725 (27x FY29E EPS Rs.26.87), +76%, BUY. Own-median cross-check Rs.519; R&D-expensed Rs.586.
- Lower circuit 22-Dec: no company news found (notes/lower_circuit_2026-12-22.md).

## 22-Dec-2026: sum of the parts (investor's request)
- SOTP sheet added to RATNAVEER_Model_v2.xlsx (scripts/add_sotp.py; run after build_model_v2.py). 0 formula errors.
- Method:
  - stainless steel at 16x FY29E EV/EBITDA (peer average);
  - CCL at 15x with a 25% execution discount until the plant runs;
  - less Mar-28E net debt;
  - 87.7 mn diluted shares.
- Result: Rs.577 a share, +40%, BUY. This is now the primary target. 27x P/E (Rs.725) is a cross-check.
- SS alone: Rs.322 a share. The CMP pays about Rs.89 for CCL (about 4x its FY29E EBITDA).
- Grid (CCL multiple; execution discount 0% / 25% / 50%):
  - 10x: Rs.549 / 492 / 435;
  - 15x: Rs.662 / 577 / 492;
  - 20x: Rs.775 / 662 / 549;
  - 25x: Rs.888 / 747 / 605.
- Note v2 updated: key-information table on SOTP; SOTP table and "what the price pays for CCL" added; 5 pages.

## 23-Dec-2026: second lower circuit; update note
- Price Rs.514.55 to 411.65 (22-Dec) to 330.60 (23-Dec, locked; Business Standard): -36% in two days.
- Same-time 20% falls on 22-Dec in AGI Infra, Hubtown, Marsons, Motisons and Shalimar Paints. The trigger was the ED FEMA searches at AGI Infra's founder (22-Dec); Marsons and Shalimar denied raid rumours.
- **Common link (our inference from StockScans shareholding and bulk deals):** the same active traders hold Ratnaveer and the others:
  - Padma Kumar (AGI 4.16%);
  - Thakkar Nileshkumar HUF and Arthkumbh Ventures (both trade AGI Infra);
  - Astorne Capital VCC (AGI, Hubtown);
  - Trade Delta (Commercial Syn Bags).
  - They held about 15% of Ratnaveer at Sep-26.
- No company filing or statement.
- Update note: Ratnaveer_Update_2026-12-23.docx (scripts/build_update_2026_12_23.py, 2 pages).
- Value at Rs.330.60: SS alone Rs.322; SOTP Rs.577 (+75%); the price pays about Rs.8 a share for CCL.
- Rating placed Under Review until the stock trades freely, the 22-23 Dec bulk deals are seen, any exchange query is answered, and the CCL trial (due by 20-Jan-2027) is confirmed.

## 23-Dec-2026: v3 (investor approved moving the base to the industry-evidence case)
- Files:
  - RATNAVEER_Model_v3.xlsx: scripts/build_model_v3.py, then scripts/add_sotp.py; 0 formula errors; checks 0.
  - Ratnaveer_Note_v3.docx: scripts/build_note_v3.py, 5 pages, checked.
  - Sensitivities re-run (notes/qfm_sensitivities.json; v2 kept as qfm_sensitivities_v2.json).
- Primary target: SOTP Rs.474, +43% on Rs.330.60, BUY by the rule, Under Review. 27x P/E cross-check Rs.530.
