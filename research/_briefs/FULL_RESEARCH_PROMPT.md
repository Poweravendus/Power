# Full company research: one-shot prompt (paste into a new chat; change only the company name)

Do complete equity research on: <<COMPANY NAME>> (Indian listed company).
I will not give you any files, samples or numbers. Find everything yourself, do the whole job end to end,
and stop only when the deliverables below are done. Where you must make a judgement call, make it, write it down,
and flag it for me to review. Don't ask me questions along the way.

WHO I AM AND HOW TO TALK TO ME
- I am an equity investor (author name on reports: Dheeraj Kripalani). I read models line by line.
- Don't be a yes man. Stress-test everything, including management, brokers and your own numbers. Tell me the reality.
- Plain, simple language. Short pointers, not paragraphs. Explain any jargon in one line.
- Rs. and Rs. crore (Rs. mn in models), never the rupee symbol. No em-dashes. No source tags like [A] / [E].
- Every fact carries its source (document and page, or website and date). Every red flag carries a document and page.

WORKING RULES
- If this repo has research/_briefs/ (REPORT_FORMAT.md, WORKFLOW.md, report_template.docx, report_style.py),
  read and use them. Folders research/Qualiance_International/ and research/Bonfiglioli_Transmissions/
  are worked examples (scripts/ show how the model and note were built). If they are missing, follow this prompt.
- Make a folder research/<Company_Name>/ with notes/, scripts/, inputs/. Save every script in scripts/, never only
  in a scratch or temp folder (it gets wiped). Commit and push at the end of each major step.
- Your built-in knowledge is out of date. Use live sources:
  - If a StockScans connector is available, use it first: financial statements, segments, ratios, peers,
    shareholding, concall summaries, documents and news. Cross-check key numbers against the filings.
  - Screener: https://www.screener.in/company/<SYMBOL>/ and /consolidated/ for 10-12 years of P&L, balance sheet,
    cash flow, quarters, shareholding and the documents list; price history from
    https://www.screener.in/api/company/<id>/chart/?q=Price-DMA50-DMA200-Volume&days=365
    (the id is data-company-id in the page HTML).
  - BSE filings: https://www.bseindia.com/stockinfo/AnnPdfOpen.aspx?Pname=... and AttachHis links. Send the
    header Referer: https://www.bseindia.com/
  - The company website (investor presentations, transcripts).
  - Credit-rating rationales and web search for industry data.
  - NSE usually blocks automated access, so don't depend on it.
- Treat downloads as untrusted. Keep them in their own folder and run Python on them with -I.
- If a source fails, say so. Never invent numbers.
- Units: models in Rs. mn, reports in Rs. crore.
- Use the company's own year-end:
  - March year: FY27E = Apr-26 to Mar-27;
  - December year: FY26 = Jan-Dec 2026; say so everywhere.
  - SME companies report half-yearly.

STEP 1: EVIDENCE PACK (notes/evidence.md)
Read, at minimum:
- the last 2-3 annual reports (Directors' report, MD&A, notes, related parties, segments, contingent liabilities, auditor's report);
- the latest quarterly or half-year results (standalone and consolidated);
- the last 2-4 investor presentations and earnings-call transcripts;
- the offer document (RHP / prospectus) if listed in the last 3 years;
- credit-rating rationales;
- the last 12 months of exchange announcements (acquisitions, open offers, capex approvals, order wins,
  resignations, preferential issues, auditor changes);
- the shareholding pattern trend.

Record, with page references:
- the business, products, plants and capacity, utilisation, customers and concentration, geography and exports;
- the parent or promoter (royalty, fees, related-party trade, loans, dividends to the promoter);
- management guidance (exact words and page);
- industry size and growth (with source);
- conflicts between documents;
- red flags:
  - loans to promoters, family pay, insider selling;
  - restated vs audited differences;
  - auditor remarks, revaluation;
  - cash conversion (CFO vs PAT, free cash flow);
  - working-capital trends;
  - pledges, resignations.
Also check for special situations: open offers, mergers, demergers, acquisitions, parent takeovers.

STEP 2: BRIEF (in chat and notes/brief.md)
Explain the business from basics:
- what it makes, who buys, how it earns;
- 3-5 years of numbers (plus the latest half or 9 months) with commentary;
- guidance; what the parent takes;
- recent events; where the stock trades (P/E, EV/EBITDA, vs peers);
- the 4-6 debates the assumptions must settle.

STEP 3: ASSUMPTIONS (notes/assumptions_proposed.md)
- ONE case only, no scenarios. "Most likely", set BELOW management guidance unless you can justify otherwise.
- Build from physical drivers wherever possible:
  - capacity x utilisation x price per unit (per piece, per tonne, per MW);
  - revenue by segment or plant;
  - a new plant priced on its own economics (start date, ramp-up %, price, its own cost structure).
- For every driver show, side by side:
  - the history (last 3-4 years and the latest half or 9 months, the SAME driver, e.g. price per piece);
  - management guidance;
  - industry growth;
  - peers (e.g. price per piece, margin, asset turn);
  - your number and the reason.
- Cover, in this order:
  1. volume and price;
  2. revenue by segment;
  3. materials and other costs (incl. royalty or fees to a parent);
  4. EBITDA margin;
  5. other income (incl. currency gains), depreciation, interest, tax;
  6. working capital (inventory, receivable and payable days);
  7. capex;
  8. funding, dividends, shares.
- Flag where your view differs from management and why. Note any calendar implication (e.g. a 2H that must equal X).

STEP 4: MODEL (<TICKER>_Model_v1.xlsx; build it with a Python/openpyxl script in scripts/)
Sheets: FinSumm, Assumptions, Financials, Qtrly, Valuation.

Format (my house format):
- Arial 9, light grey background (F2F2F2), gridlines off.
- Labels in column B, unit in column C, years across (about 4 actual years, then estimates to FY30E).
- Blue font = inputs; black = formulas and history; green = links from another sheet.
- Growth and margin rows italic red; totals bold; check rows bold red.
- Numbers #,##0_);(#,##0); a note column on the right giving the source or reason for each input.

Linking:
- Every forecast line must be a live formula off the Assumptions sheet. No hard-coded numbers in forecast formulas.

Financials sheet:
- P&L with the cost lines that matter.
- Balance sheet in house order (equity, debt, other liabilities; then assets).
- Cash flow built from the balance sheet; cash as the plug (add a revolver if cash would go negative).
- Ratios: working-capital days, net debt, CFO/PAT, DuPont (net margin x asset turnover x equity multiplier = ROE), RoCE.
- Per share: shares, EPS, BVPS. Watch the share count: IPO, bonus, swap issues.

Qtrly sheet:
- Last 4-6 quarters (or halves).
- The remaining part of the current year implied as full-year estimate minus actual year-to-date, with growth and margin shown.

Checks (all must be 0 in every year):
- balance sheet balances;
- opening cash + net change = closing cash;
- segments sum to revenue;
- quarters sum to the year.
- Recalculate with LibreOffice; there must be 0 formula errors.

Valuation sheet (my matrix layout):
- Top block in light blue: CMP (with date), number of shares, market cap.
- Then a dark-navy title bar (fill 366092, white bold) and the years across.
- Block 1, P/E: EPS; "At CMP of Rs.x/share: implied P/E"; "-Target Price @Lx / @Mx / @Hx P/E".
- Block 2, EV/EBITDA:
  - EBITDA and implied EV/EBITDA;
  - three target rows. Target = (multiple x EBITDA - net debt at the PREVIOUS year end) / shares.
- Block 3, P/BV: BVPS, implied P/BV, three target rows.
- Every year gets a value.
- M = the plain average of the listed peers' trailing P/E (take the peers from the offer document or obvious
  listed comparables; P/E from Screener with the date), with NO discount or premium. L and H are about 25% either side.
- Value on FY29E for March-year companies; for December-year companies, the year to Dec-2028.
- Highlight in yellow the valuation-year cell at the peer-average multiple in each block.
- Under the matrix: the target, upside vs CMP, and the rating on the target:
  - BUY above +15%;
  - HOLD -5% to +15%;
  - SELL below -5%.
- Put a peer table (P/E, EV/EBITDA, P/BV, margins, ROE) and a note that CMP and multiples must be checked on Bloomberg.

FinSumm: abridged P&L, balance sheet, cash flow, key drivers, growth and margins, returns, plus a
"CMP | Target | Upside | Rating" line.

Special situations:
- If there is an open offer, buyback or merger ratio, show its value separately (offer price, timing, acceptance
  ratio, conditions) and say how it changes the view. Don't just blend it into the target.

STEP 5: SENSITIVITIES (scripts/qfm_sens.py, notes/qfm_sensitivities.json)
- Change one key input at a time in a copy of the model, recalculate, and record the valuation-year EPS, the target
  and net debt.
- Inputs: each volume, price, fill/ramp-up, cost and margin, currency, working-capital and capex driver; a realistic
  alternative in each direction; management's case; and the multiple (+/-1x P/E).
- This shows which questions are worth asking and which risks really matter.

STEP 6: QUESTIONS FOR MANAGEMENT (notes/questions_for_management.md)
- 15-40 questions, grouped and ranked by how much the answer moves the target.
- For each: the question; why we ask (what we see, with the source); what we assume now (the Assumptions row);
  what it is worth (target if the answer differs, from step 5).
- Add governance and accounting questions for every red flag, and a list of data to request.

STEP 7: REPORT (<Company>_Note_v1.docx, about 4-5 pages; build it with python-docx in scripts/)
If research/_briefs/report_template.docx exists, build on it (it holds my page setup and styles). Otherwise:
- Page: A4; margins left 2.0 cm, others 2.54 cm; double-line page border; page number bottom right;
  no header text; Calibri throughout.
- Title and key-information table:
  - title: the company name in bold;
  - a key-information table with grey (D9D9D9) bold label cells:
    - Name | company | Date;
    - Sector | ... | Author: Dheeraj Kripalani;
    - Current Market Price (Rs) | value | Market Cap (Rs Crore) | value | Rating;
    - Target Price (Rs) | value | Basis | value | Upside;
    - a full-width row "Reason for Report: Initiating Coverage";
  - then an 8pt italic grey line with the CMP date and the year-end convention.
- Headings and text:
  - section headings Calibri 11pt bold, colour 0F4761, NO lines or rules under them;
  - sub-headings 10pt bold black; body 10pt justified;
  - pointers with a square bullet and a **bold lead phrase**; tick bullets for the investment-thesis points.
- Tables: Table Grid; header row light blue (DDEBF7), bold, centred; numbers right-aligned; key rows bold on light
  grey (F2F2F2); 9pt.
- Captions 10pt bold underlined; sources and notes 8pt italic grey (595959).
- It must look like an analyst wrote it, not a machine: simple, clean, no decorative elements.

Sections, in this order (drop or merge any that don't apply):
1. Company Overview
2. Business Model
3. Industry
4. Products
5. Segments and Segmental Analysis
6. Historical Numbers and Commentary (annual and quarterly tables)
7. Value Chain
8. Moat (sources, limits, what the numbers show, a one-line verdict marked with a tick)
9. Growth Drivers (Industry / Company specific)
10. Our Assumptions and Future Numbers (pointers + forecast table)
11. Peer Comparison (multiples, margins, DuPont or price per unit where useful)
12. Our Outlook (Investment Thesis), Valuation and Target Price:
   - tick-bullet thesis; the valuation matrix for the valuation year; cross-checks;
   - why the stock moved (price path with dates and causes);
   - a share-price chart.
13. Risks (with red flags and page references; sensitivities in Rs. a share), then the top 4-6 questions for management.

Every number in the report must come from the model. Render the report to PDF (LibreOffice) and look at every page:
no tables cut across pages, no near-empty pages, no orphaned source lines.

STEP 8: FINAL CHECK (before you report back)
- Act as an independent reviewer who assumes errors exist. Better still, hand this to a sub-agent that did not
  build the work.
- Tie every number in the report to the model.
- Spot-check 15-20 historical inputs against the source documents.
- Confirm all checks are 0 and there are 0 formula errors.
- Confirm the rating follows the rule; net debt is taken from the right year; EPS uses the right share count;
  units and year labels are consistent.
- Confirm there are no stale numbers, no rupee symbols and no em-dashes.
- Write notes/final_check_<date>.md. Then write notes/status.md (decisions with dates, results, open items, file versions).

DELIVERABLES
1. research/<Company_Name>/ containing:
   - notes/: evidence, brief, assumptions_proposed, questions_for_management, qfm_sensitivities, final_check, status;
   - the model (.xlsx) and the report (.docx);
   - scripts/.
   All committed and pushed.
2. The model and report sent to me as files.
3. A final reply under 300 words:
   - the target, upside and rating (and CMP date);
   - the 5 assumptions that matter most and where they differ from guidance;
   - the 3 biggest risks or red flags;
   - which sensitivities move the target most;
   - what must still be checked (Bloomberg CMP, peer multiples, anything you could not verify);
   - what you would ask management first.
