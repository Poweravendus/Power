// Builds India_Battery_Ecosystem_Fact_Base.docx in the house note style
// (Calibri, blue section heads, square bullets, plain grid tables, double page border).
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
        ImageRun, LevelFormat, ExternalHyperlink, BorderStyle, Footer, PageNumber,
        PageBorderOffsetFrom, PageBorderDisplay } = require('docx');

const F = 'Calibri';
const BLUE = '0F4761', GREY = '595959';
const TW = 11906 - 1134 - 1440; // text width (DXA): A4, left 2.0 cm, right 2.54 cm
const LINE = { line: 259, lineRule: 'auto' };

// "**bold** plain" -> runs
function runs(text, o = {}) {
  return String(text).split(/(\*\*[^*]+\*\*)/).filter(Boolean).map(s => new TextRun({
    text: s.replace(/\*\*/g, ''), font: F, size: o.size || 20, bold: s.startsWith('**') || !!o.bold,
    italics: !!o.italics, color: o.color, underline: o.underline ? {} : undefined }));
}
const title = t => new Paragraph({ spacing: { before: 0, after: 200, ...LINE }, children: runs(t, { bold: true, size: 24 }) });
const sec = t => new Paragraph({ keepNext: true, alignment: AlignmentType.JUSTIFIED, spacing: { before: 200, after: 60, ...LINE },
  children: runs(t, { bold: true, size: 22, color: BLUE }) });
const sub = t => new Paragraph({ keepNext: true, spacing: { before: 120, after: 40, ...LINE }, children: runs(t, { bold: true }) });
const cap = t => new Paragraph({ keepNext: true, spacing: { before: 80, after: 40, ...LINE }, children: runs(t, { bold: true, underline: true }) });
const body = t => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { before: 0, after: 60, ...LINE }, children: runs(t) });
const bullet = t => new Paragraph({ numbering: { reference: 'sq', level: 0 }, alignment: AlignmentType.JUSTIFIED,
  spacing: { before: 0, after: 60, ...LINE }, children: runs(t) });
const source = t => new Paragraph({ spacing: { before: 20, after: 120, ...LINE }, children: runs(t, { italics: true, size: 16, color: GREY }) });

// Plain grid table: blue-grey header, 9pt, optional right-aligned columns
const B = { style: BorderStyle.SINGLE, size: 4, color: '000000' };
const BORDERS = { top: B, bottom: B, left: B, right: B };
function table(header, rows, widths, right = []) {
  const cell = (t, i, hdr) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA }, borders: BORDERS,
    shading: hdr ? { type: ShadingType.CLEAR, fill: 'DDEBF7', color: 'auto' } : undefined,
    children: [new Paragraph({ spacing: { before: 0, after: 0, line: 240, lineRule: 'auto' },
      alignment: hdr ? AlignmentType.CENTER : (right.includes(i) ? AlignmentType.RIGHT : AlignmentType.LEFT),
      children: runs(t, { size: 18, bold: hdr }) })] });
  return new Table({ alignment: AlignmentType.CENTER, width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    columnWidths: widths, layout: 'fixed',
    rows: [new TableRow({ tableHeader: true, cantSplit: true, children: header.map((t, i) => cell(t, i, true)) }),
           ...rows.map(r => new TableRow({ cantSplit: true, children: r.map((t, i) => cell(t, i, false)) }))] });
}
const ref = (n, label, url) => new Paragraph({ spacing: { before: 0, after: 30, ...LINE }, children: [
  ...runs(`[${n}] ${label}: `, { size: 16, color: GREY }),
  new ExternalHyperlink({ link: url, children: [new TextRun({ text: url, font: F, size: 16, style: 'Hyperlink' })] })] });

const C = [];
C.push(title('India Battery Ecosystem: Fact Base and Gaps'));
C.push(source('Working note, 7-Dec-26. Section 1 of 6 drafted. Rs. crore unless stated; FY = year to March.'));

C.push(sec('Purpose'));
C.push(body('**The ask:** understand the battery ecosystem and market in detail, including prices and tenders, imports under MOOWR, the Chinese export-rebate phase-out, indigenous BESS supply chain progress by player, and Chinese technology and machinery export restrictions; then send questions, with charts.'));
C.push(body('**This note:** what is already known on each topic, with a source for each fact. Each section ends with the gaps that public data cannot answer; those gaps become the management questions.'));
C.push(cap('Sections'));
C.push(table(['#', 'Topic', 'Status'], [
  ['1', 'Battery ecosystem and market', 'Drafted'],
  ['2', 'Prices and tenders: latest', 'To follow'],
  ['3', 'Imports under MOOWR', 'To follow'],
  ['4', 'Chinese export-rebate phase-out: implications', 'To follow'],
  ['5', 'Indigenous BESS supply chain: progress by player', 'To follow'],
  ['6', 'Chinese technology and machinery export restrictions: implications', 'To follow']], [567, 6236, 1701]));
C.push(source(' '));

// ---------------- Section 1
C.push(sec('1. Battery Ecosystem and Market'));
C.push(sub('Scope and terms'));
C.push(bullet('**Battery:** lithium-ion. Demand comes from mobility (EVs) and stationary storage (BESS). Sections 2-6 are about BESS; this section covers both where they share the supply chain (materials and cells).'));
C.push(bullet('**Units:** MWh is energy stored, MW is power, hours = MWh / MW. Indian standalone BESS tenders are mostly 2-hour; RE plus storage (FDRE, peak, RTC) mostly about 4-hour. Capacities here are usable MWh unless stated.'));
C.push(bullet('**Chemistry:** LFP (lithium iron phosphate) dominates stationary storage: cheaper, safer and longer-lived. NMC is used mainly in EVs that need energy density.'));

C.push(sub('Value chain'));
C.push(cap('Seven layers, from raw material to offtaker'));
C.push(table(['Layer', 'What it is', 'Global position', 'India today'], [
  ['1. Raw materials', 'Lithium, graphite, iron phosphate, copper and aluminium foil', 'Mining spread across countries; refining concentrated in China', 'No commercial lithium refining'],
  ['2. Cell components', 'Cathode (LFP powder), anode (graphite), electrolyte, separator', 'China about 85-89% of cathode and 90-97% of anode material [1][2]', 'Early stage (Section 5)'],
  ['3. Cells', 'LFP prismatic cells; formats moving 280 Ah to 314 Ah to 500+ Ah', 'China made well over 80% of the world’s batteries in 2025 [2]', 'PLI-ACC and other plants ramping up (Section 5)'],
  ['4. DC block', 'Cells, battery management, cooling and fire protection in a 20-ft container (about 5 MWh with 314 Ah cells)', 'Chinese makers dominate', 'Mostly imported complete; local assembly starting (Pace Digitek 2.5 GWh line, Aug-26 [7])'],
  ['5. AC side and controls', 'Inverter (PCS), transformer, switchgear, energy management software (EMS)', 'Chinese and Western suppliers', 'Transformers and switchgear largely local; PCS sourcing to be confirmed'],
  ['6. Integration / EPC', 'Builds the plant at site and connects it to the grid', 'Global and local EPCs', 'Indian EPCs active (L&T, Tata Power)'],
  ['7. Developer / offtaker', 'Owns the battery and sells its service to a discom or C&I customer', '-', 'SECI, NTPC, NHPC, SJVN and state utilities contract']],
  [1474, 2721, 2551, 2551]));
C.push(source('Source: IEA [1][2]; company announcements.'));
C.push(bullet('**Where the money sits:** cells and the DC block (layers 3-4), which is where India depends most on Chinese imports. That is why the rebate cut (Section 4), MOOWR (Section 3) and Chinese export curbs (Section 6) matter.'));

C.push(sub('Cost stack'));
C.push(cap('Where the value sits'));
C.push(table(['Measure', 'Value', 'Source'], [
  ['All-in project cost outside China and US (Oct-25)', 'About $125/kWh: about $75 core equipment shipped from China plus $50 installation and grid connection', 'Ember [3]'],
  ['Split of core equipment', 'Battery (DC) about 90%; PCS and EMS about 10%', 'Ember [3]'],
  ['Cells and modules, share of total capex (2026)', 'About 25-45%, down from the early 2020s as cells got cheaper', 'pv magazine [4]'],
  ['DC block, share of capex', 'About 38% now vs 50-60% five years ago', 'Energy-Storage.news [5]'],
  ['Stationary pack price (Dec-25)', '$70/kWh average, -45% y/y; lowest LFP cell $36/kWh', 'BNEF [6]'],
  ['India all-in capex', 'Published figures conflict: Rs.0.8 crore/MWh (CTU benchmark, Sep-26) to Rs.1.25-1.8 crore/MWh (vendor estimates); our working figure about Rs.1 crore/MWh', 'GreentechLead [8]; vendor sites']],
  [2835, 4535, 1928]));
C.push(source('BNEF’s 2026 survey shows stationary prices rose in 2026 after the 2025 fall; covered in Section 2.'));

C.push(sub('Market size: India'));
C.push(cap('India BESS installed capacity vs CEA requirement (GWh)'));
C.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 0 }, children: [new ImageRun({ type: 'png',
  data: fs.readFileSync('chart_1_india_bess_installed.png'), transformation: { width: 567, height: 227 } })] }));
C.push(source('Source: India BESS Database & Model (operational to 2-Dec-26; awards to date; future awards estimated); CEA National Electricity Plan 2022-32 and Optimal Generation Mix 2029-30. CEA FY32 high-RE case: 334 GWh.'));
C.push(cap('Market numbers'));
C.push(table(['Metric', 'Figure', 'Source'], [
  ['BESS installed in India', '16.9 GWh / 5.3 GW at 2-Dec-26, up from 3.4 GWh at Mar-26 and 0.2 GWh at Mar-25', 'Our database'],
  ['Storage awarded in tenders', 'FY24 17.4, FY25 29.9, FY26 55.3, FY27 YTD 28.5 GWh', 'Our database'],
  ['BESS additions, our estimate', 'FY27E 20, FY28E 38, FY29E 53, FY30E 56 GWh a year', 'Our model'],
  ['Installed, our estimate vs CEA', 'FY30E 170 vs CEA 208 GWh; FY32E 293 vs CEA 236 (base) / 334 (high-RE)', 'Our model; CEA'],
  ['Total Li-ion demand forecasts (all uses)', 'CareEdge: about 15 GWh FY24, 54 FY27, 127 FY30. ICEA: about 115 GWh by 2030', 'CareEdge [9]; ICEA [10]'],
  ['BESS commissioning forecast', '45-50 GWh over FY27-FY28', 'CRISIL (link to be added)']],
  [2835, 4535, 1928]));
C.push(source(' '));
C.push(bullet('**Forecasts look stale or our model is high:** our BESS additions alone (about 56 GWh in FY30E) would be about 45% of the 115-127 GWh that third parties forecast for all lithium-ion demand. Those forecasts predate the FY26 award surge.'));
C.push(bullet('**Why it matters:** either way, utility BESS is likely to become India’s largest single pool of cell demand, which is the core case for domestic cell supply (Section 5).'));

C.push(sub('Who is who in India'));
C.push(table(['Layer', 'Examples (detail in Section 5)'], [
  ['Developers / owners', 'Adani Green (about 6.6 GWh operational, own build at Khavda), ACME Solar (about 6.6 GWh), Juniper, IndiGrid, ReNew, Serentica; large award winners include Reliance, NTPC, NLC, JSW Energy, Avaada, Coal India'],
  ['Integration / EPC / local assembly', 'Pace Digitek (MSEDCL build-own-operate sites; 2.5 GWh assembly line), L&T (EPC, Bihar), Tata Power (EPC and C&I)'],
  ['Cell manufacturing (planned / ramping)', 'PLI-ACC awardees (Ola Electric, Reliance, Rajesh Exports) and others (Tata Agratas, Exide, Amara Raja); status to be verified in Section 5'],
  ['Foreign suppliers into India', 'Chinese cell and DC-block makers supply most projects; supplier-wise split not public']],
  [2835, 6463]));
C.push(source('Source: our database; company announcements.'));

C.push(sub('Gaps: what public data does not tell us'));
[
  '**India capex and its split:** published all-in costs range from Rs.0.8 to Rs.1.8 crore/MWh, and there is no Indian split across cells, DC block, PCS, EPC and grid.',
  '**Import vs local content:** how much of the about 17 GWh installed (and the pipeline) came in as complete containers vs assembled locally, and from which suppliers and countries.',
  '**Demand by segment:** no recent, consistent split of India’s battery demand between BESS, EV, C&I and data centres; existing forecasts predate the award surge.',
  '**Cell format shift:** whether the move from 314 Ah to 500+ Ah cells leaves Indian lines built for older formats behind.',
  '**Who earns the margin:** how profit splits between cell makers, integrators and developers in India.',
  '**Pipeline at risk:** how much awarded capacity lacks a signed PPA or grid connection and could slip or be cancelled.'
].forEach(t => C.push(bullet(t)));

C.push(sub('Sources'));
[
  ['IEA, Global EV Outlook 2026: EV batteries', 'https://iea.org/reports/global-ev-outlook-2026/electric-vehicle-batteries'],
  ['IEA commentary, The battery industry has entered a new phase', 'https://www.iea.org/commentaries/the-battery-industry-has-entered-a-new-phase'],
  ['Ember, How cheap is battery storage', 'https://ember-energy.org/latest-insights/how-cheap-is-battery-storage/'],
  ['pv magazine, The battery cost disconnect (Apr-26)', 'https://www.pv-magazine-india.com/2026/04/30/the-battery-cost-disconnect/'],
  ['Energy-Storage.news, The shifting anatomy of BESS capex', 'https://www.energy-storage.news/what-are-the-blindspots-right-now-the-shifting-anatomy-of-bess-capex/'],
  ['BNEF, Battery pack prices: record lows (Dec-25)', 'https://about.bnef.com/insights/clean-transport/new-record-lows-for-battery-prices/'],
  ['Renewable Watch, Pace Digitek commissions 2.5 GWh BESS line (Aug-26)', 'https://renewablewatch.in/2026/08/05/pace-digitek-commissions-2-5-gwh-bess-manufacturing-line/'],
  ['GreentechLead, India BESS tender prices 2026', 'https://greentechlead.com/renewable-energy/india-bess-tender-prices-2026-winning-bids-developers-tariffs-and-major-battery-storage-projects-56234'],
  ['CareEdge, Lithium-ion battery storage report (Nov-24)', 'https://www.careratings.com/uploads/newsfiles/1731580673_Lithium-ion%20Battery%20Storage%20-%20CareEdge%20Report.pdf'],
  ['Business Standard, ICEA: Li-ion demand to reach 115 GWh by 2030 (Jul-25)', 'https://www.business-standard.com/industry/auto/india-lithium-ion-battery-demand-to-hit-115gwh-by-2030-led-by-ev-boom-125070901121_1.html']
].forEach(([l, u], i) => C.push(ref(i + 1, l, u)));

// placeholders for sections 2-6
[['2. Prices and Tenders: Latest', 'cell, DC-block and system prices; tender volumes and tariffs; what has changed recently.'],
 ['3. Imports under MOOWR', 'how the bonded-warehouse route is used for BESS imports, its scale and any policy change.'],
 ['4. Chinese Export-Rebate Phase-Out: Implications', 'size and timing of the cut; who absorbs it; effect on Indian capex and bids.'],
 ['5. Indigenous BESS Supply Chain: Progress by Player', 'announced vs commissioned capacity by company; local-content rules; cost gap vs China.'],
 ['6. Chinese Technology and Machinery Export Restrictions: Implications', 'what is restricted and its current status; exposure of Indian plants; alternatives.']]
.forEach(([t, d]) => { C.push(sec(t)); C.push(bullet('**Scope:** ' + d + ' To be drafted after review of Section 1.')); });

C.push(new Paragraph({ spacing: { before: 200, after: 0, ...LINE }, children: runs('This note is for internal discussion and does not constitute investment advice.', { italics: true, size: 16, color: GREY }) }));

const PB = { style: BorderStyle.DOUBLE, size: 12, space: 24, color: 'auto' };
const doc = new Document({
  styles: { default: { document: { run: { font: F, size: 20 } } },
    characterStyles: [{ id: 'Hyperlink', name: 'Hyperlink', run: { color: '0563C1', underline: {} } }] },
  numbering: { config: [{ reference: 'sq', levels: [{ level: 0, format: LevelFormat.BULLET, text: '', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 360 } }, run: { font: 'Wingdings' } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 },
      margin: { top: 1440, right: 1440, bottom: 1440, left: 1134, header: 708, footer: 708 },
      borders: { pageBorders: { display: PageBorderDisplay.ALL_PAGES, offsetFrom: PageBorderOffsetFrom.PAGE },
        pageBorderTop: PB, pageBorderBottom: PB, pageBorderLeft: PB, pageBorderRight: PB } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [new TextRun({ children: [PageNumber.CURRENT], font: F, size: 28, bold: true, color: '074F6A' })] })] }) },
    children: C }]
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync('India_Battery_Ecosystem_Fact_Base.docx', b); console.log('saved'); });
