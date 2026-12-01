const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, LevelFormat, BorderStyle } = require('docx');

const sections = [
  ['Debt and financing', [
    ['Facility-wise repayment schedule', 'Please share the instalment-wise repayment schedule (amount and date) for RTL-I/II, RTL-III, RTL-IV, RTL-V, NCD Series II and IV, and GRICL NCDs, and the terms of the ~Rs 12.2 bn borrowed between July and September 2026. The model currently repays each facility straight-line to its final maturity as a proxy.'],
    ['Use of H1 FY27 borrowings and cash', 'Borrowings rose by Rs 10.7 bn in H1 FY27 (Rs 115.7 bn to Rs 126.5 bn) while cash and liquid investments rose to Rs 29.5 bn. Is this pre-funding (e.g. NCD III bullet of Rs 5.0 bn due January 2027, commercial paper), an acquisition, or other use? What is the target cash balance?'],
    ['Refinancing plan', 'How will the NCD III (January 2027) and NCD V (June 2028) bullets and the commercial paper be refinanced, and on what tenor and rate?'],
    ['Cost of debt', 'The DRHP weighted average rate is 7.32% (June 2026); H1 FY27 finance cost annualises to ~7.6% including other finance costs. What rate should we use going forward, and what share of debt is floating?'],
    ['DRHP borrowings', 'Please reconcile DRHP total borrowings of Rs 115,483 mn (June 2026, adjusted for the GRICL stake) with consolidated borrowings of Rs 114,291 mn at 30 June 2026.'],
  ]],
  ['Asset-wise financials', [
    ['Intangibles and amortisation by SPV', 'Please share the toll concession intangible (and TOT upfront fee) carrying value by SPV at 31 March 2026 and the amortisation method (straight-line vs revenue-based). H1 FY27 D&A of Rs 5.7 bn annualises to ~Rs 11.3 bn, while the model amortises FY26 intangibles straight-line at ~Rs 8.4 bn p.a.; part of the gap is BETPL / UEPL ending, but the rest affects forecast PAT.'],
    ['SPV-wise H1 FY27 financials', 'Please share SPV-wise financials for H1 FY27 (April–September 2026): toll revenue (split into toll collections, annual pass compensation and NTEPL compensation), O&M and other operating expenses, major maintenance, EBITDA, tax paid, capex and closing debt / cash. Only Q1 FY27 toll revenue by asset (DRHP) and H1 YoY growth rates (investor presentation) are available; H1 toll revenue is disclosed only at portfolio level (Rs 14,037 mn).'],
  ]],
  ['Tax', [
    ['Actual tax vs valuation report tax', 'Actual current tax was Rs 2.3 bn in FY26 and Rs 1.1 bn in H1 FY27, while the valuation report projects SPV tax of ~Rs 5.0 bn in FY28 and ~Rs 2.7 bn for October 2026 to March 2027. Is the difference due to interest on Trust loans being deductible at the SPV level and Section 138 benefits? What tax should we expect in each of the next five years? (The model currently uses the valuation report tax.)'],
    ['Tax regime by SPV', 'NTEPL, GRICL, STPL, UTPL and BNHPL are valued under the new regime at 28.6%. When does each remaining SPV move to the new regime?'],
  ]],
  ['GRICL', [
    ['Stake and minority', 'The Trust holds 56.8% of GRICL (43.2% non-controlling interest). Please share GRICL standalone cash and debt, its dividend policy to the minority (Rs 515 mn paid in H1 FY27), and whether there is any plan to acquire the remaining stake.'],
    ['Vadodara–Halol diversion', 'GRICL Vadodara–Halol traffic fell 10.6% in H1 FY27 after the Delhi–Mumbai Expressway opened. When do you expect traffic to stabilise, and is the diversion fully reflected in the valuation (traffic −4.5% in FY28)?'],
  ]],
  ['Traffic, toll rates and concessions', [
    ['Traffic studies', 'The valuation report gives only portfolio traffic growth (4.23%) and a WPI range (3.9%–6.1%). Please share SPV-wise, year-wise traffic and toll-rate projections from the Ramboll / IBI traffic studies. The model currently backs out traffic growth from valuation report revenue, which gives implausible splits: NTEPL −0.9% in FY29 and −0.6% in FY30 (revenue growth ~4% vs ~5% toll-rate formula), and GRICL +0.1% in FY29 but +14.3% in FY31 (suggesting periodic, not annual, CPI toll revisions).'],
    ['Pending concession extensions', 'JPEPL and BNHPL each include a five-year extension under the target-traffic clause (worth ~Rs 4.1 bn of EV) that is pending approval. What is the status and timeline? For BNHPL the target date was October 2025: why is the test described as not yet triggered?'],
    ['H1 FY27 traffic above valuation', 'H1 FY27 traffic is well above the valuation report for several assets (GEPL +14.7% vs 6.2%; UTPL +13.9% vs 4.6%; BNHPL +11.9% vs 4.4%; NTEPL +13.1% vs 3.6%). What is driving this, is it sustainable, and will the next valuation reflect it?'],
    ['NTEPL', 'Please explain the concession reduction from FY45 to FY42 (toll revenue above target), the Manoharabad plaza toll compensation from NHAI, and the six-laning capex and timeline.'],
    ['WPI linking factor', 'The Q2 FY27 results state the NHAI proposal to cut the WPI linking factor from 1.641 to 1.561 was resolved in favour of concessionaires. Please confirm this is final (no appeal pending) and that 1.641 applies to all toll SPVs from the April 2027 revision.'],
    ['DBCPL toll escalation', 'DBCPL toll rates have a 7% fixed escalation. Is this applied every year, and in which month?'],
  ]],
  ['NDCF and distributions', [
    ['FY26 NDCF', 'Please reconcile FY26 NDCF of Rs 18,991.81 mn in the DRHP with Rs 18,119.81 mn in the audited financial statements.'],
    ['Payout policy', 'What payout of NDCF should we assume going forward, and what level of SPV-level retention and Trust-level reserves?'],
    ['DPU outlook', 'What DPU trajectory does management expect for FY27–FY29? (H1 FY27 declared: Rs 6.50 per unit.)'],
  ]],
  ['Offer', [
    ['Offer terms', 'Please confirm the Offer size (fresh issue and offer for sale), use of proceeds including any debt prepayment, and the issue price range.'],
    ['ROFO / acquisition pipeline', 'Is there a right of first offer (ROFO) or similar agreement with the Sponsor (KKR), its affiliates or any developer for road assets? The DRHP business section and investor presentations cite only the NMP 2.0 / NHAI monetisation pipeline and past third-party acquisitions. Please share any signed or targeted pipeline, expected size, and how acquisitions would be funded (debt headroom vs new units).'],
    ['DRHP key metrics', 'Please confirm the bracketed DRHP metrics: AUM for FY24 and FY25 (Rs [190,000] mn), net debt to AUM for FY25 (25%*), and net borrowings for all periods.'],
  ]],
  ['Valuation, costs and HAM assets', [
    ['Company valuation report', 'When will the company valuation report for the DRHP be available, and are any changes expected to WACC or the company-specific risk premium?'],
    ['Costs', 'Please confirm the major maintenance schedule by SPV, the 5.5% O&M escalation, and the IM / PM fee terms used in the projections.'],
    ['HAM assets', 'Please confirm the annuity receipt schedule, the status of GST reimbursement claims from NHAI, and the bank rate assumption (5.75% + 3%) used for interest on annuity.'],
  ]],
];

const children = [
  new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun('Vertis Infrastructure Trust – Questions for Management')] }),
  new Paragraph({ spacing: { after: 240 }, children: [new TextRun({ text: 'Arising from the financial model (valuation report as on 30 September 2026; H1 FY27 results). Rs mn unless stated.', italics: true, color: '595959' })] }),
];
let n = 0;
for (const [title, qs] of sections) {
  children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(title)] }));
  for (const [head, body] of qs) {
    n += 1;
    children.push(new Paragraph({
      numbering: { reference: 'qnum', level: 0 },
      spacing: { after: 120 },
      children: [new TextRun({ text: head + '. ', bold: true }), new TextRun(body)],
    }));
  }
}

const doc = new Document({
  styles: {
    default: { document: { run: { font: 'Arial', size: 20 } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', run: { font: 'Arial', size: 32, bold: true, color: '1F3864' }, paragraph: { spacing: { before: 0, after: 120 }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', run: { font: 'Arial', size: 24, bold: true, color: '1F3864' },
        paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 0,
                     border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: '1F3864', space: 2 } } } },
    ],
  },
  numbering: { config: [{ reference: 'qnum', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 360 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } }, children }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('questions', n); });
