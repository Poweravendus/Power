// Plain explainer for the Vertis model: headings + bullets only, no borders / colours / tables.
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, LevelFormat } = require('docx');

// questions for management: reuse the list in make_q.js
const qsrc = fs.readFileSync(__dirname + '/make_q.js', 'utf8');
const qblock = qsrc.slice(qsrc.indexOf('const sections = ') + 'const sections = '.length, qsrc.indexOf('];\n\nconst children') + 1);
const QFM = Function('"use strict"; return (' + qblock + ');')();

const S = []; // [type, text]  type: h1 | h2 | b | s (sub-bullet) | p
const h1 = t => S.push(['h1', t]), h2 = t => S.push(['h2', t]), b = t => S.push(['b', t]), s = t => S.push(['s', t]), p = t => S.push(['p', t]);

p('Rs mn unless stated. Base case = valuation report as on 30 September 2026 (Manish Gadia). Actuals: H1 FY27 results (Q2 FY27), annual reports, investor presentations, DRHP "Our Business" draft (21 November 2026).');

h1('1. What the model is and what it is not');
b('It rebuilds the independent valuer\'s cash flows for all 25 SPVs and rolls them up into a consolidated P&L, balance sheet, cash flow, NDCF, distribution, NAV and IRR.');
b('It is the valuer\'s case, not our own view. Every asset-level number (revenue, opex, major maintenance, capex, working capital, tax) comes from the valuation report. EV ties to the report: Rs 260,180 mn vs Rs 260,195 mn.');
b('Where we have actuals (FY24–FY26 and H1 FY27) they are used as reported. Forecasts start from 1 October 2026 (the valuation date).');
b('Things the model deliberately does not have: acquisitions, a terminal value (concessions end), a fresh issue of units (the proposed Offer is an offer for sale).');

h1('2. The company in brief');
b('Vertis Infrastructure Trust (formerly Highways Infrastructure Trust) is a road InvIT, registered with SEBI in December 2021 and privately listed on NSE on 25 August 2022.');
b('Sponsor: Galaxy Investments II (KKR-controlled). Investment Manager: Vertis Fund Advisors. Sponsor group holds 42.2% of units, public unitholders 42.2%.');
b('Portfolio: 27 projects in 25 SPVs, 8,243 lane-km in 9 states – 9 toll SPVs (11 toll projects), 15 HAM SPVs, 1 annuity SPV.');
b('Growth since listing has come from third-party acquisitions (Macquarie, Navayuga, HG Infra, PNC Infratech, TOT-16 from NHAI), funded by new units and debt. That is why FY24, FY25 and FY26 look like different companies.');
b('Privately listed means units hardly trade; the reference value is the reported NAV (Rs 106.43 per unit at 30 September 2026), not a market price.');
b('Proposed listing: the board approved conversion to a publicly listed InvIT on 24 April 2026 through an offer for sale by existing unitholders (notices of 24 April and 3 November 2026). An offer for sale brings no money into the Trust, so units, debt and DPU do not change because of it. The model therefore keeps fresh issue = 0.');
b('ROFO: none found in the DRHP business section, presentations or results. The pipeline story is NHAI\'s monetisation programme (NMP 2.0, about Rs 4.1 trn of road assets FY26–FY30). KKR has no Indian road developer to feed assets in. Asked of management.');

h1('3. AUM: why three different numbers');
b('Rs 271 bn (deck / DRHP narrative): EV of all SPVs plus cash and cash equivalents, at 30 September 2026.');
b('Rs 263.3 bn (DRHP key sheet / Asset Key): sum of per-asset AUM in the DRHP tables, toll at 31 March 2026 and HAM at 30 June 2026, excluding cash.');
b('Rs 260.2 bn (model): EV attributable to the Trust at 30 September 2026 per the valuation report, excluding cash (GRICL at 56.8%).');
b('Why the model excludes cash: NAV = AUM − (debt − cash). Cash is already in net debt; including it in AUM too would count it twice.');
b('Why 263 falls to 260: six months of annuities received (HAM receivables run down), UEPL losing half its remaining life and BETPL handed back.');

h1('4. How the sheets fit together');
b('Asset Key / Asset Detail – DRHP project tables. Reference only.');
b('Assumptions – sections 1–4: toll traffic and toll-rate assumptions; sections 5–15: every SPV line item asset by asset with totals.');
b('Asset Level – Estimate – one valuation block per SPV (25 blocks). Toll revenue is calculated here; everything else is from the valuation report.');
b('SegmentWise – totals of sections 5–15 split Toll / HAM / Annuity, plus the Trust-share block used in the NDCF.');
b('Consolidated – P&L, balance sheet, cash flow, NDCF, distribution, AUM / NAV, assumptions and debt schedule. Links only to SegmentWise totals and Qtrly.');
b('Qtrly – reported quarterly P&L, NDCF, distribution, NAV, the 31 March 2026 and 30 September 2026 balance sheet, and traffic growth by asset.');
b('IRR – returns from the entry price. FinSumm – summary in the template format; no logic of its own.');

h1('5. Assumptions sheet');
h2('Inflation');
b('WPI and CPI at 5% from FY29E, later years equal to the prior year. The valuation report assumes WPI of 3.9%–6.1% but gives no year-wise path.');
h2('Section 1 – Traffic (average daily PCU)');
b('Actuals FY19–FY26 from the investor presentations. No forecast levels: without an FY27 full-year base there is nothing to grow from.');
h2('Section 2 – Traffic growth');
b('History: calculated from section 1.');
b('FY27E: the valuation report\'s FY27 traffic growth as quoted in the Q2 FY27 investor presentation (NTEPL 3.6%, GEPL 6.2%, DBCPL 3.0%, GRICL 4.1%, STPL 5.0%, UTPL 4.6%, JPEPL −1.3%, BNHPL 4.4%). Shown for reference only; it drives nothing.');
b('FY28E: blank. FY28 toll revenue is taken straight from the valuation report.');
b('FY29E onwards: inputs, pre-filled so the model ties to the valuation report – the report\'s revenue growth divided by our toll-rate formula. They are not a traffic forecast.');
s('That is why some look odd: NTEPL −0.9% (FY29) and −0.6% (FY30), GRICL 0.1% in FY29 but 14.3% in FY31. The report only gives revenue, so the split between traffic and toll rate is ours.');
s('Real traffic forecasts need the Ramboll / IBI traffic studies (asked of management) or our own view.');
h2('Section 3 – Toll-rate growth');
b('Column C = fixed %, column D = share of the index, forecast = C + D × WPI (or CPI).');
b('NTEPL, GEPL, UTPL, JPEPL, BNHPL: 3% + 40% of WPI. STPL: 100% WPI. GRICL: 100% city CPI. DBCPL: 7% fixed.');
h2('Section 4 – Toll revenue');
b('History from annual reports. FY28E onwards linked back from Asset Level.');
h2('Why there is no FY27 full-year revenue by asset');
b('The valuation report starts at 1 October 2026 (Oct-26 to Mar-27 only). Asset-wise H1 FY27 revenue is not disclosed: the DRHP has Q1 FY27 only, the deck has H1 growth % and a portfolio total (Rs 14,037 mn). Any FY27 full-year number per asset would be an estimate, so none is shown.');
h2('Sections 5–15 – asset-wise line items (IndiGrid layout)');
b('Revenue, opex, premium, EBITDA, major maintenance, capex, HAM principal, change in WC, tax, FCFF and EV at year end – each listed for all 25 SPVs with segment (column C) and Trust share (column D).');
b('Each section has Total (100%) and Total – Trust share (GRICL at 56.8%). These totals feed SegmentWise, which feeds Consolidated.');

h1('6. Asset Level – Estimate (one block per SPV)');
h2('Toll revenue');
b('6MFY27 (Oct-26 to Mar-27) and FY28: typed from the valuation report.');
b('FY29 onwards: prior year × (1 + traffic growth) × (1 + toll-rate growth).');
b('Last concession year: the fraction is typed in the formula, e.g. NTEPL FY42 × 9.5/12. After the concession ends the cell is 0.');
b('Concession ends used: NTEPL Jan-42, GEPL Sep-43, DBCPL Dec-33, GRICL Mar-38, STPL Sep-31, UTPL Jan-36, JPEPL Nov-43 and BNHPL Mar-43 (both include a pending 5-year extension worth about Rs 4.1 bn of EV).');
h2('Other lines');
b('Opex, major maintenance, premium, capex, change in WC and tax: valuation report, year by year.');
b('HAM assets: finance income, O&M income and principal recovered, from the valuation report.');
b('FCFF = EBITDA − major maintenance − premium − capex + HAM principal − change in WC − tax.');
h2('Present value factor');
b('What Rs 1 received in that year is worth today (30 September 2026): 1 ÷ (1 + WACC)^years.');
b('Years are mid-points (0.25 for Oct–Mar, then 1, 2, 3…) because cash comes in through the year, not on 31 March.');
b('NTEPL at 8.84% WACC: Rs 100 in 6MFY27 is worth Rs 97.9 today, in FY29 Rs 84.4, in FY42 Rs 28.3. PV = FCFF × factor; the sum of PVs = EV.');
h2('EV at FY end and the ^0.5');
b('What the SPV would be worth if revalued at the end of each year: present value of all later cash flows. Summed across SPVs it is the model\'s AUM in future years.');
b('Excel NPV assumes cash at the end of each year; the valuer assumes mid-year. Multiplying by (1 + WACC)^0.5 moves every cash flow half a year earlier. Without it, EV at year end would be about 4% too low.');
b('Small approximation: the last concession year is a part year, so its true mid-point is a little different. The effect is negligible; today\'s EV uses the report\'s exact factors.');
h2('Premium – only GEPL and JPEPL');
b('Their concession agreements require a share of toll revenue to the authority (GEPL: NHAI / Gujarat PWD; JPEPL: Government of Rajasthan). The valuation report says this is unique to these two. Rs 84 mn in 6MFY27, Rs 175 mn in FY28.');
b('NTEPL paid its fee upfront (TOT), other toll assets are plain BOT, HAM assets receive rather than pay.');
h2('Principal recovered on HAM receivable');
b('NHAI owes each HAM SPV for the road it built; this sits on the balance sheet as a receivable and is paid in semi-annual annuities over 15 years.');
b('Each annuity = interest (finance income, P&L) + O&M payment (P&L) + principal (repayment of the receivable – not profit). Like a home-loan EMI.');
b('Principal reduces the HAM receivable on the balance sheet, is a cash inflow, is added back in FCFF and is included in NDCF as annuity cash.');
b('It is lumpy: in years when NHAI reimburses periodic maintenance more of the payment is O&M and less principal. Negative values mean income booked exceeds cash received (annuity timing) and reverse the next year.');
b('Total: Rs 2.8 bn (H2 FY27), Rs 5.8 bn (FY28), Rs 3.4 bn (FY29), Rs 4.3 bn (FY30).');
h2('Valuation check');
b('Each block: PV of explicit cash flows + PV of WC released = EV; × Trust interest = EV attributable; compared with the report\'s EV table (difference 0.0% on every SPV).');
b('Row 7 (C7 = 6): months from the valuation date to 31 March 2027, used by Consolidated for the Oct–Mar part of FY27E.');

h1('7. SegmentWise');
b('Toll / HAM / Annuity rows and totals for each line item at 100% – these feed the Consolidated P&L.');
b('Trust-share block (GRICL at 56.8%): toll revenue, annuity cash, opex incl. premium, tax, major maintenance / capex / WC, FCFF and AUM – these feed the NDCF and AUM.');
b('Check row: toll + annuity − opex − tax − MM/capex/WC − FCFF = 0 in every year.');
b('This restructure found a bug: NBPL (the one annuity asset) had its revenue in the toll-revenue row, so the old NDCF annuity line missed it (Rs 238 mn H2 FY27, Rs 476 mn FY28). Fixed: FY27E DPU 10.75 → 10.91, FY28E 9.06 → 9.37.');

h1('8. Consolidated P&L');
h2('How FY27E is built');
b('FY27E = H1 FY27 actual (Qtrly, Q1 + Q2) + Oct–Mar forecast. Needed because the valuation report covers only Oct–Mar and there is no asset-wise H1 data.');
h2('Revenue: FY26 38,193 → FY27E 40,905 (+7%) → FY28E 39,052 (−5%) → FY29E 43,216 (+11%) → FY31E 48,252');
b('FY27E = H1 actual 20,669 + Oct–Mar 20,236.');
b('FY28E falls: UEPL ends March 2027, BETPL ended September 2026 (in H1 actual only), HAM finance income declines as receivables run down.');
b('FY29E rises: toll growth plus a peak in HAM O&M income (NHAI reimburses periodic maintenance).');
h2('EBITDA: FY26 27,780 → FY27E 31,080 (76%) → FY28E 29,986 (77%) → FY29E 29,669 (69%) → FY31E 37,299');
b('FY29E margin dip: major maintenance spikes to Rs 6.5 bn (resurfacing cycle in the valuation report). Lumpy, not a trend.');
b('IM fee and Trust expenses: FY27E = H1 × 2, then +5% a year.');
h2('Other income: FY27E 2,486 → FY28E 1,783');
b('FY27E includes Rs 1,063 mn non-cash modification gain in Q2 – one-off. From FY28E = 6% yield on cash (about Rs 29 bn).');
h2('D&A: FY26 12,812 → FY27E 9,833 → FY28E onwards 8,351 flat');
b('Toll intangibles at 31 March 2026 amortised straight-line over the 13.6-year weighted remaining life.');
b('Weak spot: H1 FY27 actual D&A annualises to about Rs 11.3 bn. Part of the fall is real (BETPL and UEPL end), but PAT is probably overstated by Rs 1–2 bn a year. No effect on NDCF, DPU, NAV or IRR. Needs intangibles by SPV (asked).');
h2('Finance cost: FY26 9,317 → FY27E 9,185 → FY28E 8,649 → FY31E 6,697');
b('7.32% (DRHP weighted average) × average debt. Falls as the repayment proxy reduces debt.');
h2('Tax: current tax FY26 2,291 → FY27E 3,755 → FY28E 5,000 → FY31E 6,440');
b('Forecast = the valuation report\'s SPV tax. This is the biggest gap vs history: actual tax has run at roughly half. NTEPL pays no tax until FY35 in the report (TOT fee amortisation).');
b('Deferred tax: H1 actual only; nil in forecast.');
h2('Non-controlling interest (GRICL 43.2%)');
b('43.2% of GRICL profit. The dividend to the minority is capped at their opening equity plus their share of PAT, so NCI equity stops at zero (FY31E) instead of going negative. Trapped cash stays in GRICL.');
h2('PAT to unitholders: FY26 6,317 → FY27E 9,436 → FY28E 9,248 → FY31E 16,448');

h1('9. Balance sheet and cash flow');
b('FY27E balance sheet = 31 March 2026 ± H1 FY27 movement for items without a driver (e.g. provisions = PY + 1,088.78). The 30 September 2026 balance sheet is in Qtrly for reference.');
b('Driven items: intangibles fall by D&A, HAM receivable by principal, receivables / inventory / payables by working-capital days (10 / 6.3 / 66), debt by the debt schedule, equity by PAT less distribution.');
b('Cash flow has no inputs: every line is a balance-sheet movement or P&L item. Closing cash equals balance-sheet cash (check row = 0); balance-sheet difference = 0 in every year.');
b('H1 items now linked from Qtrly instead of typed assumptions: net borrowings drawn in H1 (126,464 − 115,740 = 10,724) and dividend paid to the GRICL minority (515).');
h2('Cash: FY26 14,500 → FY27E 29,719, then about Rs 28–34 bn');
b('Jumps in FY27E because the Trust borrowed Rs 10.7 bn in H1 and held it. Stays high because the model distributes 100% of NDCF, so the pile is never used. In reality it would pre-fund bullets or acquisitions (asked).');

h1('10. Debt schedule');
b('Borrowings: FY26 115,740 → FY27E 122,510 → FY28E 113,790 → FY31E 87,242 → FY36E 44,778.');
b('Proxy: each facility repaid straight-line to its disclosed final maturity; bullets (NCD III January 2027, NCD V June 2028) and commercial paper assumed refinanced to FY42. Gives about Rs 8.5–9.3 bn of repayment a year.');
b('This is the single biggest driver of DPU. Most InvITs refinance rather than amortise; if Vertis does, DPU is materially higher. Instalment schedule asked of management.');
b('Net debt / AUM: 38% (FY26) → 36% → 34% → 30% (FY30E) → 9% (FY36E).');

h1('11. NDCF and distribution (management presentation format)');
b('Same layout as the investor-presentation bridge: SPV level (toll revenue, annuity cash, opex, EBITDA, treasury income, tax, maintenance/capex/WC, SPV debt servicing, other SPV items) then Trust level (Trust expenses, reserves, debt servicing).');
b('GRICL is taken pro-rata (56.8%), as management does.');
b('History: FY25 and FY26 from the May-25 and May-26 decks; tie to reported (13,778 and 18,685). FY24 has no bridge – reported NDCF only. Payout has been 95–97% of NDCF.');
b('FY27E = H1 bridge from the November 2026 deck + Oct–Mar forecast.');
h2('Trust NDCF: FY26 18,685 → FY27E 16,468 → FY28E 14,142 → FY29E 11,780 → FY30E 16,626 → FY31E 19,546');
h2('DPU (Rs): FY26 12.00 → FY27E 10.91 → FY28E 9.37 → FY29E 7.80 → FY30E 11.01 → FY31E 12.94');
b('Why it falls in FY27E–FY29E:');
s('Debt servicing: Rs 9.6 bn in FY26 → Rs 15.2 bn FY27E → Rs 17.4 bn FY28E (full-year interest on higher debt plus the repayment proxy).');
s('Tax: valuation-report tax Rs 5.0 bn in FY28E vs about Rs 2.5 bn actually paid in FY26.');
s('FY29E: major maintenance Rs 6.5 bn.');
s('H2 FY27 NDCF is only about Rs 6.3 bn vs Rs 10.1 bn actual in H1 – the same two assumptions.');
b('Why it recovers from FY30E: interest falls with debt, maintenance normalises, toll revenue grows.');
b('Read FY28–FY29 DPU as conservative, not a forecast, until management confirms tax and repayment.');

h1('12. AUM, NAV and IRR');
b('AUM forward = Σ Trust share of EV at each year end: 263,514 (FY26) → 256,734 (FY27E) → 247,069 → 226,625 (FY30E) → 123,387 (FY36E). Falls because concessions are finite – every year of cash collected is a year of value gone.');
b('NAV per unit (model): 107.47 (FY26) → 108.57 (FY27E) → about 108 to FY29E, then 100.58 (FY31E) and 74.44 (FY36E). Holds while debt repayment keeps pace with run-off, then declines.');
b('IRR at entry Rs 106.43 (September 2026 NAV, placeholder for the Offer price): hold to maturity 7.2%, exit at model NAV at end-FY31 8.6%.');
b('At Rs 114: 6.2% and 6.7%. You pay about 7% above NAV and the model NAV is about Rs 100 by FY31. On the valuer\'s numbers that is below the 7–10% WACC the valuer itself uses.');
b('What would lift it: tax nearer the actual run-rate, refinancing instead of amortising, traffic continuing at 10–13% (H1 FY27) instead of about 4%. Acquisitions would add assets but also debt or units.');
b('The ₹114 price should be treated with caution: privately listed units barely trade.');

h1('13. Qtrly sheet');
b('Reported quarterly P&L (14 quarters) with checks vs reported PBT and vs annual PBT.');
b('"Mapped to model lines" block: groups about 20 reported expense lines into the model\'s 5 lines so Consolidated FY27E can pick up H1 with a short formula.');
b('4QFY24: O&M Rs 8,759 mn (vs about Rs 400 mn normally) – reported number, one-off, gives the 24.5% quarterly and 41% FY24 margin. Not traced; ask if FY24 comes up. The Rs 3 mn gap vs annual PBT is a reporting difference.');
b('Also: quarterly NDCF, DPU and payout; NAV; the 31 March 2026 / 30 September 2026 balance sheet; YoY traffic and revenue growth by asset.');

h1('14. Data quality and fixes already made');
b('The valuation report is a scanned PDF. Tables were read by OCR and verified by position and by table identities (revenue − expenses = EBITDA; FCFF × factor = PV). An earlier misread put UTPL tax into the WC row; corrected.');
b('Valuation-report memo rows removed; premium and tax now taken directly from the report (they no longer flex with our revenue).');
b('NBPL annuity revenue added to the NDCF (see section 7). GRICL minority dividend capped (section 8).');

h1('15. Known simplifications');
b('Base case = valuer\'s case; traffic growth from FY29 is implied, not forecast.');
b('FY27E = H1 actual + Oct–Mar; no asset-wise FY27.');
b('D&A straight-line on FY26 intangibles; likely understated.');
b('Debt repaid straight-line to maturity (proxy).');
b('Tax = valuation-report tax (above actual run-rate).');
b('100% payout of NDCF (history 95–97%) – input C192 on Consolidated.');
b('JPEPL / BNHPL include unapproved 5-year extensions (about Rs 4.1 bn of EV).');
b('No acquisitions, no fresh issue (Offer is an OFS).');

h1('16. Questions for management');
let qn = 0;
for (const [title, qs] of QFM) {
  h2(title);
  for (const [head, body] of qs) { qn += 1; b(`${qn}. ${head}: ${body}`); }
}

const children = [new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun('Vertis Infrastructure Trust – Model Explainer')] })];
for (const [t, x] of S) {
  if (t === 'h1') children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(x)] }));
  else if (t === 'h2') children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(x)] }));
  else if (t === 'p') children.push(new Paragraph({ spacing: { after: 160 }, children: [new TextRun(x)] }));
  else children.push(new Paragraph({ numbering: { reference: 'bul', level: t === 's' ? 1 : 0 }, spacing: { after: 60 }, children: [new TextRun(x)] }));
}

const doc = new Document({
  styles: {
    default: { document: { run: { font: 'Arial', size: 20 } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', run: { font: 'Arial', size: 28, bold: true }, paragraph: { spacing: { before: 0, after: 160 }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', run: { font: 'Arial', size: 24, bold: true },
        paragraph: { spacing: { before: 280, after: 100 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', run: { font: 'Arial', size: 21, bold: true },
        paragraph: { spacing: { before: 160, after: 60 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: 'bul', levels: [
    { level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 260 } } } },
    { level: 1, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 260 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } }, children }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync(process.argv[2], buf); console.log('paragraphs', children.length, 'questions', qn); });
