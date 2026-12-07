// Builds India_BESS_Expert_Call_Questionnaire.docx in the house note style.
// Questions only; exhibits (chart or table) placed under the question they support.
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
        ImageRun, LevelFormat, BorderStyle, Footer, PageNumber, PageBorderOffsetFrom, PageBorderDisplay } = require('docx');

const F = 'Calibri', BLUE = '0F4761', GREY = '595959';
const LINE = { line: 259, lineRule: 'auto' };
function runs(text, o = {}) {
  return String(text).split(/(\*\*[^*]+\*\*)/).filter(Boolean).map(s => new TextRun({
    text: s.replace(/\*\*/g, '').replace(/\b([A-Z][a-z]{2})-(\d{2})\b/g, '$1\u2011$2').replace(/\b(\d{1,2})-([A-Z][a-z]{2})\b/g, '$1\u2011$2'), font: F, size: o.size || 20, bold: s.startsWith('**') || !!o.bold,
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

// Plain grid table (house style): blue-grey header, 9pt, optional right-aligned columns
const TB = { style: BorderStyle.SINGLE, size: 4, color: '000000' };
const TBORDERS = { top: TB, bottom: TB, left: TB, right: TB };
function table(header, rows, widths, right = []) {
  const cell = (t, i, hdr) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA }, borders: TBORDERS,
    shading: hdr ? { type: ShadingType.CLEAR, fill: 'DDEBF7', color: 'auto' } : undefined,
    children: [new Paragraph({ spacing: { before: 0, after: 0, line: 240, lineRule: 'auto' },
      alignment: hdr ? AlignmentType.CENTER : (right.includes(i) ? AlignmentType.RIGHT : AlignmentType.LEFT),
      children: runs(t, { size: 18, bold: hdr }) })] });
  return new Table({ alignment: AlignmentType.CENTER, width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    columnWidths: widths, layout: 'fixed',
    rows: [new TableRow({ tableHeader: true, cantSplit: true, children: header.map((t, i) => cell(t, i, true)) }),
           ...rows.map(r => new TableRow({ cantSplit: true, children: r.map((t, i) => cell(t, i, false)) }))] });
}

const C = [];
C.push(title('India Battery Storage: Questions for Industry Expert Call'));
C.push(source('December 2026', { indent: 0 }));

// ---- 1. Ecosystem and market
C.push(sec('Battery Ecosystem and Market'));
C.push(q('India has added ~13.6 GWh of BESS so far in FY27, taking installed capacity to ~16.9 GWh. Two developers, Adani Green and ACME Solar, account for ~78% of these additions, and about half is merchant capacity rather than tender-linked (Exhibit 1). Is this concentration likely to persist as VGF and FDRE awards get commissioned, and which developers are likely to scale up next?', { keepNext: true }));
C.push(cap('Exhibit 1: India BESS commissioned in FY27 so far, by developer (MWh)'));
C.push(table(['Developer', 'FY27 YTD', 'Share', 'Route', 'Installed base'], [
  ['ACME Solar', '5,311', '39%', 'FDRE-linked, merchant', '6,635'],
  ['Adani Green', '5,256', '39%', 'Merchant (co-located, Khavda)', '6,632'],
  ['Pace Digitek', '955', '7%', 'Discom contract (MSEDCL)', '975'],
  ['IndiGrid', '860', '6%', 'VGF / state tenders', '900'],
  ['Juniper Green', '595', '4%', 'Merchant', '695'],
  ['Others', '605', '4%', 'FDRE / RTC, discom, C&I', '1,098'],
  ['**Total**', '**13,582**', '**100%**', '', '**16,935**'],
], [2000, 1300, 900, 3000, 1500], [1, 2, 4]));
C.push(source('Source: India BESS database (commissioned projects, 1-Apr-26 to 2-Dec-26; company filings and trade press). Installed base as of 2-Dec-26. Others include Serentica, ReNew and Tata Power.'));
C.push(q('What are the major growth drivers for storage over the next three to four years: VGF tenders, FDRE/RTC and peak-power tenders, storage co-located with solar, merchant arbitrage, C&I and data centres, or the move to longer durations? Which could surprise on the upside?'));
C.push(q('Close to 131 GWh of storage has been awarded since FY24 against ~17 GWh installed. What are the key challenges to execution and growth (PPA/PSA signing, transmission connectivity, financing, equipment supply), and which is the binding constraint?'));
C.push(q('CEA estimates India needs ~208 GWh of BESS by FY30 and ~236 GWh by FY32. In your view, what is an achievable installed base five years from now, and what would need to go right to get there?'));
C.push(q('From an investor’s point of view, in which part of the BESS value chain (cell manufacturing, container assembly, PCS and EMS, integration/EPC, or ownership and operation) can India become a major player, and where will most of the growth and value creation be over the next five years?'));
C.push(q('Which players are best positioned across the value chain today, and which new entrants (power developers, conglomerates, EPC and electrical equipment companies) are looking at storage? How do you see competition and returns evolving as more of them come in?'));
C.push(q('How far is India behind China on cost and scale in storage, and can the gap narrow meaningfully over the next three to five years, or does India remain largely an assembler of Chinese cells?'));

// ---- 2. Prices and tenders
C.push(sec('Prices and Tenders'));
C.push(q('Lithium carbonate has roughly halved in the last three months, from ~$23k/t in Sep-26 to ~$13k/t, after rising from ~$13k/t a year ago to a peak of ~$29k/t in May-26 (Exhibit 2). With what lag do such moves feed into cell and BESS system prices, and how do you see costs shaping up over the next 6-12 months?', { keepNext: true }));
C.push(cap('Exhibit 2: China lithium carbonate price ($ thousand/tonne)'));
C.push(image('chart_2_lithium_carbonate.png', 567, 212));
C.push(source('Source: Bloomberg (China lithium carbonate 99.5%, delivered; daily, to 7-Dec-26).'));
C.push(q('Over the last 12 months, winning 2-hour tariffs have risen from ~Rs.1.6-1.9 lakh/MW/month (Nov-25) to ~Rs.2.3-2.4 lakh in recent awards (Exhibit 3), in step with the lithium spike and the cut in China’s export rebate. With lithium now falling back, do you expect tariffs to soften again in upcoming tenders, or has bidding become more disciplined?', { keepNext: true }));
C.push(cap('Exhibit 3: India 2-hour standalone BESS tariffs by tender, last 18 months (Rs. lakh/MW/month)'));
C.push(image('chart_3_india_2h_tariffs.png', 567, 212));
C.push(source('Source: India BESS tender database. Capacity-weighted winning tariff per tender, by award month; 2-hour standalone BESS only.'));
C.push(q('Do you see a risk of project cancellations or renegotiation, either among late-2025 awards bid at ~Rs.1.6-1.9 lakh before costs rose, or among higher-tariff awards that discoms may hold back on as battery prices fall and newer tenders come in cheaper? How significant could this be?'));
C.push(q('How do you see the tender pipeline over the next 12-18 months, and how dependent is it on VGF? Can standalone storage stand on its own once VGF tapers off?'));

// ---- 3. MOOWR
C.push(sec('Imports under MOOWR'));
C.push(q('Customs offices have treated BESS inconsistently under MOOWR: some allow developers to defer customs duty and GST, while others have rejected or held up applications, leaving a tax burden of ~31% of import value. The Finance Ministry is now considering a uniform approach. What are your views on the policy, and how could it boost the industry in the near term?', { keepNext: true }));
C.push(q('A CBIC clarification on whether BESS qualifies under MOOWR is expected. Do you expect it to allow BESS uniformly, or restrict it, and by when?', { keepNext: true }));
C.push(q('If it is allowed uniformly, how much could it lower capex and tariffs, and would it bring more competition into bidding?'));

// ---- 4. China export-rebate phase-out
C.push(sec('Chinese Export-Rebate Phase-Out'));
C.push(q('China’s export VAT rebate on batteries, cut from 13% to 9% in Dec-24 and to 6% in Apr-26, goes to zero from 1-Jan-27. With significant spare capacity in China, how much of this do you expect Chinese suppliers to absorb, and how much will reach Indian buyers?'));
C.push(q('What does this mean for BESS costs and tariffs in 2027? Is it already priced into recent bids at ~Rs.2.3-2.4 lakh, or should we expect a step-up?'));
C.push(q('Do you expect a rush of shipments ahead of the Jan-27 change, followed by a slowdown in imports in the first half of 2027?'));

// ---- 5. Indigenous supply chain (power-sector view; company-level detail via auto team)
C.push(sec('Indigenous BESS Supply Chain'));
C.push(q('How ready is domestic supply to serve grid storage at scale over the next two to three years, or will local content remain limited to container assembly, PCS and EMS?'));
C.push(q('Will Indian cell makers prioritise EV cells or storage cells, and when do you expect India-made cells to be used meaningfully in grid-scale projects?'));
C.push(q('Domestic content is already required at 20% on VGF projects (Dec-25), a Nov-26 draft extends it to RE-plus-storage and BESS tenders, and an approved list of battery manufacturers (similar to ALMM for solar) is under discussion. Do you expect a battery ALMM, and by when? What would it mean for project costs and timelines?'));
C.push(q('Taken together (removal of China’s export rebate, the outcome on MOOWR and tighter domestic-content rules), does domestic container and cell manufacturing become cost-competitive with imports, and by when?'));

// ---- 6. Chinese technology / machinery export restrictions
C.push(sec('Chinese Technology and Machinery Export Restrictions'));
C.push(q('China’s licensing requirement on LFP cathode and lithium-processing technology (Jul-25) remains in force, while broader curbs on battery materials, production equipment and know-how (Oct-25) are suspended only until 10-Jan-27. Do you expect the suspension to be extended again, or the curbs to take effect?'));
C.push(q('If the curbs take effect, how much would they delay India’s cell and cathode plans, and are non-Chinese alternatives (Korean, Japanese or European equipment, or in-house development) workable at a reasonable cost?'));
C.push(q('Does this push developers to rely even more on imported Chinese containers in the near term, and how does that sit with the push for domestic content?'));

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
