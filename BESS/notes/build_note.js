const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
        HeadingLevel, ImageRun, LevelFormat, ExternalHyperlink, BorderStyle, Footer, PageNumber } = require('docx');

const FONT = 'Arial', BODY = 20; // 10pt
const W = 9638; // A4 text width at 2 cm margins (DXA)
const p = (text, o = {}) => new Paragraph({ spacing: { after: 100 }, ...o.para, children: runs(text, o) });
function runs(text, o = {}) {
  // **bold** segments
  return String(text).split(/(\*\*[^*]+\*\*)/).filter(Boolean).map(s =>
    new TextRun({ text: s.replace(/\*\*/g, ''), bold: s.startsWith('**') || o.bold, italics: o.italics, size: o.size || BODY, font: FONT, color: o.color }));
}
const bullet = (text, lvl = 0) => new Paragraph({ numbering: { reference: 'b', level: lvl }, spacing: { after: 60 }, children: runs(text) });
const h1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: t, font: FONT })] });
const h2 = t => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: t, font: FONT })] });
const border = { style: BorderStyle.SINGLE, size: 4, color: 'BFBFBF' };
const borders = { top: border, bottom: border, left: border, right: border };
function table(header, rows, widths) {
  const sum = widths.reduce((a, b) => a + b, 0);
  const cell = (t, i, hdr) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA }, borders,
    shading: hdr ? { type: ShadingType.CLEAR, fill: 'D9D9D9', color: 'auto' } : undefined,
    margins: { top: 60, bottom: 60, left: 90, right: 90 },
    children: String(t).split('\n').map(line => new Paragraph({ children: runs(line, { bold: hdr, size: 18 }) })) });
  return new Table({ width: { size: sum, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: header.map((t, i) => cell(t, i, true)) }),
           ...rows.map(r => new TableRow({ children: r.map((t, i) => cell(t, i, false)) }))] });
}
const gap = () => new Paragraph({ spacing: { after: 120 }, children: [] });
const src = (n, label, url) => new Paragraph({ numbering: { reference: 'n', level: 0 }, spacing: { after: 40 },
  children: [new TextRun({ text: label + ' – ', size: 18, font: FONT }), new ExternalHyperlink({ link: url, children: [new TextRun({ text: url, style: 'Hyperlink', size: 18, font: FONT })] })] });

const C = [];
C.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: 'India Battery Ecosystem – Fact Base and Gaps', font: FONT })] }));
C.push(p('Working note | 7 December 2026 | Section 1 of 6 drafted', { italics: true, color: '595959' }));
C.push(h2('Purpose'));
C.push(p('The request: “Wanted to understand the battery eco-system/market in detail, including update on prices/tenders etc, imports under MOOWR scheme, implications of Chinese rebate phase out, indigenous BESS supply chain progress for various players, and implications of Chinese technology/machinery export restrictions. Please send me questions based on this, along with charts.”', { italics: true }));
C.push(p('This note collects what is already known on each of the six topics, with a source for every fact. Each section ends with the **gaps**: what public data cannot tell us. Those gaps become the questions for management; the facts become the charts.'));
C.push(table(['#', 'Topic', 'Status'], [
  ['1', 'Battery ecosystem / market', 'Drafted (this version)'],
  ['2', 'Prices and tenders – latest', 'To follow'],
  ['3', 'Imports under MOOWR', 'To follow'],
  ['4', 'Chinese export-rebate phase-out – implications', 'To follow'],
  ['5', 'Indigenous BESS supply chain – progress by player', 'To follow'],
  ['6', 'Chinese technology / machinery export restrictions – implications', 'To follow']], [600, 6538, 2500]));

// ---------------- Section 1
C.push(h1('1. Battery ecosystem / market'));
C.push(h2('1.1 Scope and terms'));
C.push(bullet('**Battery** here means lithium-ion. Demand comes from two worlds: **mobility** (EVs) and **stationary storage** (BESS). Sections 2–6 of the request are about BESS; this section covers both where they share the supply chain (materials and cells).'));
C.push(bullet('**MWh** = energy stored; **MW** = power; **hours** = MWh ÷ MW. Indian standalone BESS tenders are mostly 2-hour; RE + storage (FDRE, peak, RTC) mostly ~4-hour. Capacities in this note are usable (discharge) MWh unless stated.'));
C.push(bullet('**Chemistry:** LFP (lithium iron phosphate) dominates stationary storage – cheaper, safer, longer cycle life. NMC is used mainly in EVs that need energy density.'));

C.push(h2('1.2 The value chain – seven layers'));
C.push(table(['Layer', 'What it is', 'Global position', 'India today'], [
  ['1. Raw materials', 'Lithium, graphite, iron phosphate, copper/aluminium foil', 'Mining spread across countries; refining concentrated in China', 'No commercial lithium refining'],
  ['2. Cell components', 'Cathode (LFP powder), anode (graphite), electrolyte, separator', 'China ~85–89% of cathode and ~90–97% of anode material (IEA) [1][2]', 'Early stage – detail in Section 5'],
  ['3. Cells', 'LFP prismatic cells; formats moving 280 Ah → 314 Ah → 500+ Ah', 'China made well over 80% of the world’s batteries in 2025 (IEA) [2]', 'PLI-ACC and other plants ramping up – Section 5'],
  ['4. DC block (container)', 'Cells + battery management system + cooling + fire protection in a 20-ft container (~5 MWh with 314 Ah cells)', 'Chinese makers dominate', 'Mostly imported complete; local assembly starting (e.g. Pace Digitek 2.5 GWh line, Aug-26 [7])'],
  ['5. AC side and controls', 'Inverter (PCS), transformer, switchgear, energy management software (EMS)', 'Mixed: Chinese and Western suppliers', 'Transformers / switchgear largely local; PCS sourcing to be confirmed'],
  ['6. Integration / EPC', 'Builds the plant at site and connects it to the grid', 'Global and local EPCs', 'Indian EPCs active (e.g. L&T, Tata Power)'],
  ['7. Developer → offtaker', 'Owns the battery; sells its service to a discom or C&I customer', 'n/a', 'Central agencies (SECI, NTPC, NHPC, SJVN) and state utilities contract; developers listed in 1.5']],
  [1500, 2650, 2744, 2744]));
C.push(p('Read-across: the money sits in layers 3–4 (cells and DC block), which is exactly where India depends most on imports from China. That is why the rebate (Section 4), MOOWR (Section 3) and Chinese export curbs (Section 6) matter.', { para: { spacing: { before: 120, after: 100 } } }));

C.push(h2('1.3 Where the value sits – cost stack'));
C.push(table(['Measure', 'Value', 'Source'], [
  ['All-in BESS project cost, outside China/US (Oct-25)', '~$125/kWh: ~$75 core equipment shipped from China + ~$50 installation and grid connection', 'Ember [3]'],
  ['Within core equipment', 'Battery (DC) equipment ~90%; PCS + EMS ~10%', 'Ember [3]'],
  ['Cells and modules as share of total capex (2026)', '~25–45%, down from the early 2020s as cells got cheaper', 'pv magazine [4]'],
  ['DC block as share of capex', '~38% now vs 50–60% five years ago', 'Investor quoted by Energy-Storage.news [5]'],
  ['Stationary battery pack price (Dec-25)', '$70/kWh average, –45% y/y; lowest LFP cell $36/kWh', 'BNEF [6]'],
  ['India all-in capex', 'Published figures conflict: ₹0.8 cr/MWh (CTU benchmark, Sep-26) to ₹1.25–1.8 cr/MWh (vendor estimates); our working assumption ~₹1 cr/MWh', 'GreentechLead (secondary) [8]; vendor sites']],
  [3000, 4138, 2500]));
C.push(p('Note: BNEF’s 2026 survey indicates stationary storage prices **rose** in 2026 after the 2025 fall – covered in Section 2 (prices).', { para: { spacing: { before: 120, after: 100 } } }));

C.push(h2('1.4 Market size – India'));
C.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, children: [new ImageRun({ type: 'png', data: fs.readFileSync('chart_1_india_bess_installed.png'), transformation: { width: 620, height: 310 } })] }));
C.push(p('Chart 1. Source: India BESS Database & Model (operational projects to 2-Dec-26; awards to date; future awards estimated); CEA National Electricity Plan 2022-32 and Optimal Generation Mix 2029-30.', { italics: true, size: 16, color: '595959' }));
C.push(table(['Metric', 'Figure', 'Source'], [
  ['BESS installed in India', '16.9 GWh / 5.3 GW at 2-Dec-26, up from 3.4 GWh at Mar-26 and 0.2 GWh at Mar-25', 'Our database (company filings, news)'],
  ['Storage awarded in tenders', 'FY24 17.4 → FY25 29.9 → FY26 55.3 → FY27 YTD 28.5 GWh', 'Our database'],
  ['BESS additions, our estimate', 'FY27E 20 → FY28E 38 → FY29E 53 → FY30E 56 GWh a year', 'Our model'],
  ['Installed, our estimate vs CEA', 'FY30E 170 GWh vs CEA 208; FY32E 293 vs CEA 236 (base) / 334 (high-RE)', 'Our model; CEA'],
  ['Total Li-ion demand forecasts (all segments)', 'CareEdge: ~15 GWh FY24 → ~54 FY27 → ~127 GWh FY30. ICEA: ~115 GWh by 2030', 'CareEdge (Nov-24) [9]; ICEA (Jul-25) [10]'],
  ['BESS commissioning forecast', '45–50 GWh over FY27–FY28', 'CRISIL']],
  [2600, 4538, 2500]));
C.push(p('Read-across: on our model, BESS additions alone (~56 GWh in FY30E) would be **~45% of the 115–127 GWh** that third parties forecast for all lithium-ion demand. Those forecasts were made before the FY26 award surge, so they may understate stationary demand – or our BESS model is too high. Either way, utility BESS is likely to become India’s largest single pool of cell demand, which is the core of why domestic cell supply (Section 5) matters.', { para: { spacing: { before: 120, after: 100 } } }));

C.push(h2('1.5 Who is who in India'));
C.push(table(['Layer', 'Examples (detail and progress in Section 5)'], [
  ['Developers / owners', 'Adani Green (~6.6 GWh operational, own build at Khavda), ACME Solar (~6.6 GWh), Juniper, IndiGrid, ReNew, Serentica; large award winners include Reliance, NTPC, NLC, JSW Energy, Avaada, Coal India'],
  ['Integration / EPC / local assembly', 'Pace Digitek (MSEDCL build-own-operate sites; 2.5 GWh assembly line), L&T (EPC, Bihar), Tata Power (EPC and C&I)'],
  ['Cell manufacturing (planned / ramping)', 'PLI-ACC awardees (Ola Electric, Reliance, Rajesh Exports) and others (Tata Agratas, Exide, Amara Raja) – status to be verified in Section 5'],
  ['Foreign suppliers into India', 'Chinese cell and DC-block makers supply most projects – supplier-wise split not public (gap)']],
  [2600, 7038]));

C.push(h2('1.6 Gaps – what public data does not tell us'));
[
  '**India capex and its split.** Published all-in costs range from ₹0.8 to ₹1.8 cr/MWh, and there is no Indian split across cells, DC block, PCS, EPC and grid.',
  '**Import vs local content.** How much of the ~17 GWh installed (and the pipeline) came in as complete containers vs assembled locally, and from which suppliers and countries.',
  '**Demand by segment.** No recent, consistent split of India’s battery demand between BESS, EV, C&I and data centres; existing forecasts predate the award surge.',
  '**Cell format shift.** Whether the move from 314 Ah to 500+ Ah cells leaves Indian lines built for older formats behind.',
  '**Who earns the margin.** How profit splits between cell makers, integrators and developers in India.',
  '**Pipeline at risk.** How much awarded capacity lacks a signed PPA or grid connection and could slip or be cancelled.'
].forEach(t => C.push(bullet(t)));

C.push(h2('Sources – Section 1'));
[
  ['IEA, Global EV Outlook 2026 – EV batteries', 'https://iea.org/reports/global-ev-outlook-2026/electric-vehicle-batteries'],
  ['IEA commentary, The battery industry has entered a new phase', 'https://www.iea.org/commentaries/the-battery-industry-has-entered-a-new-phase'],
  ['Ember, How cheap is battery storage (Dec-25)', 'https://ember-energy.org/latest-insights/how-cheap-is-battery-storage/'],
  ['pv magazine, The battery cost disconnect (Apr-26)', 'https://www.pv-magazine-india.com/2026/04/30/the-battery-cost-disconnect/'],
  ['Energy-Storage.news, The shifting anatomy of BESS capex', 'https://www.energy-storage.news/what-are-the-blindspots-right-now-the-shifting-anatomy-of-bess-capex/'],
  ['BNEF, Battery pack prices – record lows (Dec-25)', 'https://about.bnef.com/insights/clean-transport/new-record-lows-for-battery-prices/'],
  ['Renewable Watch, Pace Digitek commissions 2.5 GWh BESS line (Aug-26)', 'https://renewablewatch.in/2026/08/05/pace-digitek-commissions-2-5-gwh-bess-manufacturing-line/'],
  ['GreentechLead, India BESS tender prices 2026', 'https://greentechlead.com/renewable-energy/india-bess-tender-prices-2026-winning-bids-developers-tariffs-and-major-battery-storage-projects-56234'],
  ['CareEdge, Lithium-ion battery storage report (Nov-24)', 'https://www.careratings.com/uploads/newsfiles/1731580673_Lithium-ion%20Battery%20Storage%20-%20CareEdge%20Report.pdf'],
  ['Business Standard, ICEA: Li-ion demand to reach 115 GWh by 2030 (Jul-25)', 'https://www.business-standard.com/industry/auto/india-lithium-ion-battery-demand-to-hit-115gwh-by-2030-led-by-ev-boom-125070901121_1.html']
].forEach(([l, u], i) => C.push(src(i + 1, l, u)));

// placeholders
[['2. Prices and tenders – latest', 'Cell, DC-block and system prices; tender volumes and tariffs; what has changed recently.'],
 ['3. Imports under MOOWR', 'How the bonded-warehouse route is used for BESS imports, its scale and any policy change.'],
 ['4. Chinese export-rebate phase-out – implications', 'Size and timing of the cut; who absorbs it; effect on Indian capex and bids.'],
 ['5. Indigenous BESS supply chain – progress by player', 'Announced vs commissioned capacity by company; local-content rules; cost gap vs China.'],
 ['6. Chinese technology / machinery export restrictions – implications', 'What is restricted and its current status; exposure of Indian plants; alternatives.']]
.forEach(([t, d]) => { C.push(h1(t)); C.push(p('Scope: ' + d)); C.push(p('To be drafted after review of Section 1.', { italics: true, color: '595959' })); });

const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: BODY } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', run: { font: FONT, size: 36, bold: true }, paragraph: { spacing: { before: 0, after: 80 }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 28, bold: true }, paragraph: { spacing: { before: 320, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 22, bold: true }, paragraph: { spacing: { before: 220, after: 100 }, keepNext: true, outlineLevel: 1 } }]
  },
  numbering: { config: [
    { reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 260 } } } }] },
    { reference: 'n', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '[%1]', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 460, hanging: 460 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ children: ['Page ', PageNumber.CURRENT], size: 16, font: FONT, color: '7F7F7F' })] })] }) },
    children: C }]
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync('India_Battery_Ecosystem_Fact_Base.docx', b); console.log('saved'); });
