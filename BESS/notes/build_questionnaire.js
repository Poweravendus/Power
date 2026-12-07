// Builds India_BESS_Expert_Call_Questionnaire.docx in the house note style.
// Questions only; exhibits (chart or table) placed under the question they support.
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
        ImageRun, LevelFormat, BorderStyle, Footer, PageNumber, PageBorderOffsetFrom, PageBorderDisplay } = require('docx');

const F = 'Calibri', BLUE = '0F4761', GREY = '595959';
const LINE = { line: 259, lineRule: 'auto' };
function runs(text, o = {}) {
  return String(text).split(/(\*\*[^*]+\*\*)/).filter(Boolean).map(s => new TextRun({
    text: s.replace(/\*\*/g, '').replace(/\b([A-Z][a-z]{2})-(\d{2})\b/g, '$1\u2011$2'), font: F, size: o.size || 20, bold: s.startsWith('**') || !!o.bold,
    italics: !!o.italics, color: o.color, underline: o.underline ? {} : undefined }));
}
const title = t => new Paragraph({ spacing: { before: 0, after: 60, ...LINE }, children: runs(t, { bold: true, size: 24 }) });
const sec = t => new Paragraph({ keepNext: true, spacing: { before: 240, after: 80, ...LINE }, children: runs(t, { bold: true, size: 22, color: BLUE }) });
const q = (t, o = {}) => new Paragraph({ numbering: { reference: 'q', level: 0 }, alignment: AlignmentType.JUSTIFIED, keepNext: !!o.keepNext, keepLines: true,
  spacing: { before: 0, after: 100, ...LINE }, children: runs(t) });
const cap = t => new Paragraph({ keepNext: true, spacing: { before: 60, after: 40, ...LINE }, indent: { left: 360 }, children: runs(t, { bold: true, underline: true }) });
const source = (t, o = {}) => new Paragraph({ spacing: { before: 20, after: 140, ...LINE }, indent: { left: o.indent ?? 360 }, children: runs(t, { italics: true, size: 16, color: GREY }) });
const image = (file, w, h) => new Paragraph({ keepNext: true, alignment: AlignmentType.CENTER, spacing: { before: 0, after: 0 },
  children: [new ImageRun({ type: 'png', data: fs.readFileSync(file), transformation: { width: w, height: h } })] });

const C = [];
C.push(title('India Battery Storage: Questions for Industry Expert Call'));
C.push(source('December 2026', { indent: 0 }));

// ---- 1. Ecosystem and market
C.push(sec('Battery Ecosystem and Market'));
C.push(q('India has added ~13.5 GWh of BESS so far in FY27, taking installed capacity to ~16.9 GWh as of Dec-26 (Exhibit 1). What is the realistic annual run-rate of additions over FY28-30E, and is the CEA requirement of ~208 GWh by FY30 achievable?', { keepNext: true }));
C.push(cap('Exhibit 1: India BESS installed capacity vs CEA requirement (GWh)'));
C.push(image('chart_1_india_bess_installed.png', 567, 227));
C.push(source('Source: India BESS database (commissioned projects to 2-Dec-26; awarded and expected tenders); CEA National Electricity Plan 2022-32 and Optimal Generation Mix 2029-30.'));
C.push(q('Close to 131 GWh of storage has been awarded since FY24. What share is likely to be commissioned on schedule, and where are the bottlenecks: PPA/PSA signing, transmission connectivity, land or equipment supply?'));
C.push(q('What is the expected demand mix over the next three to four years across standalone VGF tenders, FDRE/RTC/peak-power tenders, C&I and data centres? Which segment could surprise on the upside?'));
C.push(q('Are tenders likely to shift from 2-hour to 4-hour and longer durations? How would that change project returns and the choice of supplier?'));
C.push(q('Across the value chain (cells, DC block assembly, integration/EPC and ownership), where are returns likely to settle in India over the next three years, and which layer is most exposed to margin pressure?'));
C.push(q('What share of BESS installed in India so far came in as fully imported containers versus locally assembled units? How concentrated is the supplier base, and which Chinese and domestic suppliers are gaining share?'));

// ---- 2. Prices and tenders
C.push(sec('Prices and Tenders'));
C.push(q('Lithium carbonate in China rose from a 2025 low of ~$8k/t (Jun-25) to ~$29k/t in May-26 and has since fallen back to ~$13k/t (Exhibit 2). How much did battery cell prices move with it, and where are they now compared with 2025?', { keepNext: true }));
C.push(cap('Exhibit 2: China lithium carbonate price ($ thousand/tonne)'));
C.push(image('chart_2_lithium_carbonate.png', 567, 212));
C.push(source('Source: Bloomberg (China lithium carbonate 99.5%, delivered; daily, to 7-Dec-26).'));
C.push(q('What does a 2-hour and a 4-hour BESS cost in India today on an all-in basis (Rs. crore/MWh)? How much of that is the battery container, and how much is EPC, land and grid connection?'));
C.push(q('Two-hour standalone tariffs fell from ~Rs.4.5 lakh/MW/month in Mar-24 to ~Rs.1.6 lakh in Nov-25, and recent awards are back at ~Rs.2.3-2.4 lakh (Exhibit 3). What drove the rebound, and where do tariffs settle over the next 12 months?', { keepNext: true }));
C.push(cap('Exhibit 3: India 2-hour standalone BESS tariffs by tender (Rs. lakh/MW/month)'));
C.push(image('chart_3_india_2h_tariffs.png', 567, 212));
C.push(source('Source: India BESS tender database. Capacity-weighted winning tariff per tender, by award month; 2-hour standalone BESS only.'));
C.push(q('Were the lowest bids of late 2025 viable? Are any of those projects now at risk of delay or renegotiation?'));
C.push(q('What volume of BESS tenders is expected over the next 12-18 months, and which states and agencies will lead?'));
C.push(q('How dependent is the tender pipeline on VGF, and what happens to tariffs once it tapers off?'));

// ---- 3. MOOWR
C.push(sec('Imports under MOOWR'));
C.push(q('MOOWR for BESS is under review by the Finance Ministry following the Ministry of Power\u2019s meeting with industry in Apr-26. Do you expect the government to withdraw or restrict it, as it did for solar generation in Dec-24, and over what timeframe?'));
C.push(q('If it is withdrawn, what is the impact on project costs and tariffs? Basic customs duty on grid-scale BESS is 10% plus surcharge, with 18% IGST on top.'));
C.push(q('What happens to projects already bid or under construction on the assumption of MOOWR? Would they be grandfathered or protected under change-in-law?'));
C.push(q('Would withdrawal meaningfully help domestic cell and battery manufacturers, or mainly raise the cost of storage?'));

// ---- 4. China export-rebate phase-out
C.push(sec('Chinese Export-Rebate Phase-Out'));
C.push(q('China’s export VAT rebate on batteries was cut from 13% to 9% in Dec-24 and to 6% in Apr-26, and is abolished from 1\u2011Jan\u201127. With Chinese makers sitting on significant spare capacity, how much of this will they pass on to Indian buyers, and how much will they absorb in margins?'));
C.push(q('What does full removal mean for landed BESS costs and tariffs in India in 2027? Is it already priced into the recent bids at ~Rs.2.3-2.4 lakh/MW/month?'));
C.push(q('Did Indian developers bring forward orders and shipments ahead of the Jan-27 cut-off? Does that create a lull in imports in 1H27?'));
C.push(q('Does the removal narrow the cost gap enough to make domestic cell and container manufacturing competitive, particularly if MOOWR is also restricted?'));

// ---- 5. Indigenous supply chain (power-sector view; company-level detail via auto team)
C.push(sec('Indigenous BESS Supply Chain'));
C.push(q('How ready is domestic supply for grid storage? Can developers source India-made cells and containers at scale for projects commissioning in FY28, or is local content still limited to assembly, PCS and EMS?'));
C.push(q('What is the cost premium of a domestic container over an imported one today, and how quickly does it close?'));
C.push(q('Are Indian cell makers prioritising EV cells or storage cells? Which domestic suppliers do developers and lenders regard as bankable for grid storage?'));
C.push(q('In practice, how are developers meeting the 20% domestic-content requirement on VGF projects?'));

// ---- 6. Chinese technology / machinery export restrictions
C.push(sec('Chinese Technology and Machinery Export Restrictions'));
C.push(q('China’s licensing requirement on LFP cathode and lithium-processing technology (Jul-25) remains in force, while broader curbs on battery materials, production equipment and know-how (Oct-25) are suspended only until 10\u2011Jan\u201127. Do you expect the suspension to be extended again, or the curbs to take effect?'));
C.push(q('If the curbs take effect, what is the impact on India’s cell and cathode projects? How dependent are they on Chinese equipment, process know-how and technicians?'));
C.push(q('Are there workable alternatives (Korean, Japanese or European equipment and technology, or in-house development), and at what cost and delay?'));
C.push(q('Does this push developers to rely even more on imported Chinese containers in the near term, and how does that sit with domestic-content requirements?'));

const PB = { style: BorderStyle.DOUBLE, size: 12, space: 24, color: 'auto' };
const doc = new Document({
  styles: { default: { document: { run: { font: F, size: 20 } } } },
  numbering: { config: [{ reference: 'q', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 360 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 },
      margin: { top: 1440, right: 1440, bottom: 1440, left: 1134, header: 708, footer: 708 },
      borders: { pageBorders: { display: PageBorderDisplay.ALL_PAGES, offsetFrom: PageBorderOffsetFrom.PAGE },
        pageBorderTop: PB, pageBorderBottom: PB, pageBorderLeft: PB, pageBorderRight: PB } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [new TextRun({ children: [PageNumber.CURRENT], font: F, size: 28, bold: true, color: '074F6A' })] })] }) },
    children: C }]
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync('India_BESS_Expert_Call_Questionnaire.docx', b); console.log('saved'); });
