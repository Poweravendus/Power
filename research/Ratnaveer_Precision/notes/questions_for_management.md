# Ratnaveer: questions for management (22-Dec-2026)

Target base Rs.475 (27x FY29E EPS Rs.17.58). Each 1x of P/E = Rs.17.6 a share. Sensitivities change one input at a time (scripts/qfm_sens.py, notes/qfm_sensitivities.json). Ranked by how much the answer moves the target.

## A. Copper clad laminates (the swing factor)

**Q1. Line timing.** When exactly did line 1 start trial production, and what are the firm dates (machinery ordered, paid, shipped) for lines 2-5? Why did the dates differ between the 3-Nov call and the 26-Nov press release?
- Why we ask: commissioning slipped from Nov-2026 (PPT Q1FY27 p.8) to Feb-2027; two different schedules within 23 days (Q2FY27 call p.4-5; PR 26-Nov p.2).
- We assume: 0.10 / 1.42 / 3.92 / 5.00 line-years FY27E-FY30E (Assumptions row 21).
- What it is worth: one year's delay Rs.323 (-152); failure Rs.236 (-238).

**Q2. Orders.** Name the customers, volumes, prices, tenure and penalties behind "orders for nearly 50% of capacity". Are these purchase orders, LOIs or "soft confirmations"? Are prices fixed or linked to copper and glass cloth?
- Why we ask: in May "not any kind of confirmation right now, because it's too early" (Q4FY26 call p.11); in Nov "orders from two companies, contract talks with seven" (Q2FY27 call p.9).
- We assume: utilisation 30% / 55% / 65% / 75% (row 24).
- What it is worth: utilisation 10-15 points lower Rs.420 (-55); management's full ramp (with its price and margin) Rs.1,514.

**Q3. Price per sheet.** What thickness, copper weight and size is the "sheet" in the 79.2 lakh capacity? Why did the implied price move from about Rs.947 (Rs.750 crore plan) to Rs.2,531 (Rs.2,005 crore plan) within weeks?
- Why we ask: PPT Q1FY27 p.7 vs PR 26-Nov-2026 p.4.
- We assume: Rs.1,800 / 1,700 / 1,500 / 1,400 per sheet (row 26).
- What it is worth: Rs.947 gives Rs.387 (-88); Rs.1,200 gives Rs.427 (-48); Rs.2,531 gives Rs.639 (+164).

**Q4. CCL cost structure.** Cost per sheet by copper foil, glass cloth, resin, power, labour; who supplies them; are they also on allocation?
- Why we ask: the guided 25.9% EBITDA margin (PR 26-Nov) is above what we see as sustainable for a new entrant; raw materials are also rising.
- We assume: 0% / 12% / 16% / 17% (row 36).
- What it is worth: 10% margin Rs.385 (-89); 25.9% Rs.622 (+147).

**Q5. Qualification.** How long do PCB makers take to approve a new laminate (automotive, telecom)? Which UL / IPC approvals are in hand?
- Why we ask: vendor support is committed for 18-24 months post commissioning "through customer approvals" (PPT Q2FY27 p.7).
- We assume: slow ramp as above.

**Q6. Competition.** What do you know of Wipro's and Kaynes' laminate projects (approved under ECMS) and of Chinese pricing once glass-cloth supply eases?
- Why we ask: "there is no producer available in our country" (Q2FY27 call p.6) vs PIB release (Jan-2026) approving Wipro's copper clad laminate project.

**Q7. Funding and subsidy.** Total CCL cost (Rs.338 crore, Rs.351 + 46 crore, or Rs.472 crore?), term loans sanctioned, subsidy amount, conditions and timing.
- We assume: Rs.430 crore CCL plus solar; subsidy Rs.100 crore in FY29-FY30 (rows 60-61).
- What it is worth: no subsidy Rs.470 (-5) but FY29E net debt +Rs.50 crore; capex +25% Rs.458 (-17).

## B. Stainless steel business

**Q8. Margin path.** What takes the SS EBITDA margin from 9.4% (Q2FY27) to the guided 12.25% this year and 13.4% in FY29? The Nov-2025 call promised 13.5% for FY27.
- We assume: 10.0% / 10.5% / 10.8% / 11.0% (row 34).
- What it is worth: -1 point Rs.432 (-42); +1 point Rs.517 (+42); guidance Rs.586 (+111).

**Q9. Volumes by product for H1FY27 and plan for FY28-FY29.** Capacity and production by line; when Phase II capacity is ready.
- Why we ask: capacity figures conflict across AR26 p.10-11, LOF p.30-31 and Infomerics p.5.
- We assume: 52,000 / 58,000 / 63,000 / 67,000 t (rows 6-10).
- What it is worth: -5% volume Rs.453 (-22); +5% Rs.496 (+22).

**Q10. Finishing-sheet realisation.** Why did revenue per kg fall from Rs.206 to Rs.161 in FY26 while tonnes rose 21%? Grade mix (200-series), job work, or price?
- Why we ask: LOF p.27-28 and p.30-31.
- We assume: blended realisation +4% / +3% / +3% after FY27E (row 14).
- What it is worth: flat realisation Rs.445 (-29).

**Q11. Exports.** Exports are only 5% of revenue despite "No.1 exporter of washers". What is the export plan, and what happened to the European acquisition (66% gross margin, 3% net margin target)?

## C. Accounting and governance (each is a red flag)

**Q12. R&D capitalisation.** What physically is the Rs.56.4 crore of raw material capitalised as "self-generated R&D" in FY26 (and Rs.39.1 crore in FY25)? Where is that asset now, what is its useful life, and why is it not inventory or cost? Who is Upendra Nath Mahto and why does he certify both capacity and R&D?
- Why we ask: AR26 note 61 p.207; AR25 note 61A p.151; RHP p.40. Capitalised R&D was 75% of FY26 PBT.
- What it is worth: on R&D-expensed EPS, 27x gives Rs.336 (-139).

**Q13. Dies and tools Rs.83.1 crore capitalised in FY25.** Made in-house from what? Depreciation life?

**Q14. Cash flow.** Why is CFO negative in FY26 and H1FY27 despite record profit? When does it turn? Why were advances to suppliers Rs.169.5 crore at Mar-26 (AR26 note 14)? Who are those suppliers; any related to the promoter?

**Q15. Receivables.** Receivables rose 166% on 20% revenue growth. Top 10 debtors, terms, and why the ageing table shows Rs.5.6 crore in the 2-3 year bucket when nothing was over a year old a year earlier (AR26 note 10.1 p.182)?
- We assume: 60-62 days (row 52). 75 days adds about Rs.83 crore to FY29E net debt.

**Q16. Debt and margin money.** Why raise Rs.235 crore of equity in FY26 and also add Rs.140 crore of borrowings, with Rs.178 crore lying in FDs as LC margin? What is the Rs.590 crore "total indebtedness" in the LOF (p.33)?

**Q17. Tax.** What is the Rs.13.9 crore "Others" credit in the FY26 tax reconciliation (AR26 note 18.2 p.188)? Why did the auditor add an emphasis of matter on tax in the Q2FY27 review?
- We assume: 16% rising to 22%. 25% tax gives Rs.444 (-31).

**Q18. Promoter.** Why did the promoter convert warrants at Rs.143 and Rs.159 but not subscribe to the rights at Rs.264? Will he convert the 38.0 lakh warrants at Rs.159 (Rs.45 crore due)? Why the repeated loans to and from the MD (Rs.72 crore in, Rs.95 crore out in FY26)?

**Q19. Share price.** Are you aware of any reason for the 20% fall on 22-Dec-2026 or the heavy bulk-deal trading? Any surveillance action by the exchanges?

**Q20. Staff cost.** How much employee cost was capitalised into the CCL project in H1FY27 (Q2 employee cost Rs.1.9 crore vs Rs.3.5 crore in Q1)?

**Q21. Disclosure errors.** AR26 note 15 shows preferential price Rs.134 and warrant price Rs.133 vs Rs.143 in AR25; employee count 380 vs 800+; auditor refers to a dividend that was never proposed. Who reviews the annual report?

## Data to request
- Monthly tonnes and revenue by product, H1FY27 and FY26.
- CCL: customer list with contracted volumes and prices; capex by line; subsidy sanction letters; technology agreement with the Chinese partner.
- Fixed-asset register for the R&D and dies/tools assets.
- Top 10 debtors and suppliers (with advance balances); related-party confirmations.
- Bank sanction letters (fund and non-fund limits) and covenant compliance.
