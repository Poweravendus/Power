// Builds India_BESS_Expert_Call_Questionnaire.docx in the house note style.
// Questions only; exhibits (chart or table) placed under the question they support.
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
        ImageRun, ExternalHyperlink, LevelFormat, BorderStyle, Footer, PageNumber, PageBorderOffsetFrom, PageBorderDisplay } = require('docx');

const F = 'Calibri', BLUE = '0F4761', GREY = '595959';
const LINE = { line: 259, lineRule: 'auto' };
function runs(text, o = {}) {
  return String(text).split(/(\*\*[^*]+\*\*)/).filter(Boolean).map(s => new TextRun({
    text: s.replace(/\*\*/g, '').replace(/\b([A-Z][a-z]{2})-(\d{2})\b/g, '$1\u2011$2').replace(/\b(\d{1,2})-([A-Z][a-z]{2})\b/g, '$1\u2011$2').replace(/(\d)-(\d)/g, '$1\u2011$2'), font: F, size: o.size || 20, bold: s.startsWith('**') || !!o.bold,
    italics: !!o.italics, color: o.color, underline: o.underline ? {} : undefined }));
}
const title = t => new Paragraph({ spacing: { before: 0, after: 60, ...LINE }, children: runs(t, { bold: true, size: 24 }) });
const sec = t => new Paragraph({ keepNext: true, spacing: { before: 240, after: 80, ...LINE }, children: runs(t, { bold: true, size: 22, color: BLUE }) });
const q = (t, o = {}) => new Paragraph({ numbering: { reference: 'q', level: 0 }, alignment: AlignmentType.JUSTIFIED, keepNext: !!o.keepNext, keepLines: true,
  spacing: { before: 0, after: 100, ...LINE }, children: runs(t) });
const cap = t => new Paragraph({ keepNext: true, spacing: { before: 60, after: 40, ...LINE }, indent: { left: 360 }, children: runs(t, { bold: true, underline: true }) });
const source = (t, o = {}) => new Paragraph({ spacing: { before: 20, after: 140, ...LINE }, indent: { left: o.indent ?? 360 }, children: runs(t, { italics: true, size: 16, color: GREY }) });
// Source line with hyperlinks: parts are strings or { text, link }
const sourceLinks = parts => new Paragraph({ spacing: { before: 20, after: 140, ...LINE }, indent: { left: 360 },
  children: parts.flatMap(x => typeof x === 'string' ? runs(x, { italics: true, size: 16, color: GREY })
    : [new ExternalHyperlink({ link: x.link, children: [new TextRun({ text: x.text, font: F, size: 16, italics: true, color: '0563C1', underline: {} })] })]) });
const snip = (file, w, h) => new Paragraph({ keepNext: true, alignment: AlignmentType.CENTER, spacing: { before: 40, after: 0 },
  indent: { left: 360, right: 0 },
  children: [new ImageRun({ type: 'png', data: fs.readFileSync(file), transformation: { width: w, height: h } })] });
const image = (file, w, h) => new Paragraph({ keepNext: true, alignment: AlignmentType.CENTER, spacing: { before: 0, after: 0 },
  children: [new ImageRun({ type: 'png', data: fs.readFileSync(file), transformation: { width: w, height: h } })] });

// Plain grid table (house style): blue-grey header, 9pt, optional right-aligned columns
const TB = { style: BorderStyle.SINGLE, size: 4, color: '000000' };
const TBORDERS = { top: TB, bottom: TB, left: TB, right: TB };
function table(header, rows, widths, right = []) {
  const cell = (t, i, hdr) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA }, borders: TBORDERS, margins: { left: 100, right: 100, top: 20, bottom: 20 },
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
C.push(title('India Battery Storage: Questionnaire'));
C.push(source('December 2026', { indent: 0 }));

// ---- 1. Ecosystem and market
C.push(sec('Battery Ecosystem and Market'));
C.push(q('India has ~20 GWh of BESS (battery energy storage systems) installed today (Exhibit 1). CEA (Central Electricity Authority) plans need ~208 GWh by FY30 (extract below) and ~236 GWh by FY32, which means adding ~57 GWh a year from here, more than twice the current pace of ~25 GWh a year. Is this achievable, and what installed base is realistic by FY30?', { keepNext: true }));
C.push(snip('cea_ogm_snip.png', 520, 95));
C.push(sourceLinks(['Source: CEA, ', { text: 'Report on Optimal Generation Capacity Mix for 2029-30, Version 2.0 (Apr-23)', link: 'https://jmkresearch.com/wp-content/uploads/2023/05/Report_on_Optimal_Generation_Mix_in_year_2030_1683189805.pdf' }, ', p.26. FY32: CEA National Electricity Plan 2022-32, ', { text: 'PIB, 31-May-23', link: 'https://pib.gov.in/PressReleasePage.aspx?PRID=1928750' }, ' (47.24 GW / 236.22 GWh BESS).']));
C.push(cap('Exhibit 1: India BESS installed capacity by developer, as of 8-Dec-26 (MWh)'));
C.push(table(['Developer', 'Installed (MWh)', 'Share'], [
  ['Adani Green', '10,142', '50%'],
  ['ACME Solar', '6,635', '33%'],
  ['Pace Digitek', '975', '5%'],
  ['IndiGrid', '900', '4%'],
  ['Juniper Green', '695', '3%'],
  ['Others', '1,098', '5%'],
  ['**Total**', '**20,445**', '**100%**'],
], [3200, 2000, 1400], [1, 2]));
C.push(new Paragraph({ spacing: { after: 100 }, children: [] }));
C.push(q('The main forces behind storage demand today are discoms (state power distribution companies) using BESS to meet the evening peak, and the emerging need for RTC (round-the-clock) green power from data centres and industry. How are these two likely to grow over the next five years, and which will be the larger? Could anything else, such as grid services (frequency support, easing transmission congestion), become a meaningful source of demand?'));
C.push(q('Renewable peak power is now priced on par with new coal: SECI’s (Solar Energy Corporation of India) 4-hour peak-supply tender cleared at ~Rs.6.0/kWh in Aug-26, against Rs.5.4-6.3/kWh for new coal bids in 2025, although the Ministry of Power cautions that the two are not directly comparable. Yet the government still plans ~97 GW of new coal and lignite capacity by FY35. Will states start choosing storage-backed renewables over new thermal to meet peak demand, or will coal remain the default for firm capacity?', { keepNext: true }));
C.push(sourceLinks(['Source: ', { text: 'PIB, Ministry of Power reply in Rajya Sabha, 9-Feb-26', link: 'https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2225430&reg=3&lang=1' }, ' (new coal TBCB tariffs of Rs.5.38-6.30/kWh from 2025 bids; ~97 GW additional coal and lignite capacity by 2034-35).']));
C.push(q('Close to 131 GWh of storage has been awarded since FY24, over six times what is installed. How much of this is likely to get built, and what is the main constraint: discoms signing PSAs (power sale agreements), transmission connectivity or financing?'));
C.push(q('About 60% of the capacity added in FY27 so far is merchant, mainly at Adani Green’s Khavda and ACME Solar’s projects, earning from the gap between solar-hour and evening-peak prices on IEX (Indian Energy Exchange). That gap has widened, averaging ~Rs.6.7/kWh over Apr-Oct 2026 against ~Rs.5.4 a year earlier, with evening prices close to the Rs.10/kWh cap (Exhibit 2). Is this sustainable as more storage comes on, or will the spread narrow?', { keepNext: true }));
C.push(cap('Exhibit 2: IEX day-ahead price, solar hours vs evening peak (Rs./kWh, monthly average)'));
C.push(image('chart_4_iex_spread.png', 567, 212));
C.push(source('Source: IEX (day-ahead market)'));
C.push(q('Where in the BESS value chain will value accrue over the next five years: cell manufacturing, container assembly, PCS (power conversion systems) and EMS (energy management systems), system integration and EPC (engineering, procurement and construction), or owning and operating projects? Which types of players are best positioned?'));
C.push(q('For renewable developers, storage is moving from an add-on to a requirement: a growing share of new tenders comes with storage attached, such as solar-plus-storage, FDRE (firm and dispatchable renewable energy) and RTC, and plain daytime solar earns less as solar-hour prices fall (Exhibit 2). Will developers who cannot build and run storage at scale lose out in bidding, and does adding storage raise or dilute project returns compared with plain solar?'));

// ---- 2. Prices and tenders
C.push(sec('Prices and Tenders'));
C.push(q('Lithium carbonate has roughly halved in the last three months, from ~$23k/t in Sep-26 to ~$13k/t, after rising from ~$13k/t a year ago to a peak of ~$29k/t in May-26 (Exhibit 3). With what lag do such moves reach cell and system prices, and what is the outlook for landed BESS costs in India over the next 6-12 months?', { keepNext: true }));
C.push(cap('Exhibit 3: China lithium carbonate price ($ thousand/tonne)'));
C.push(image('chart_2_lithium_carbonate.png', 567, 212));
C.push(source('Source: Bloomberg'));
C.push(q('Winning 2-hour tariffs rose from ~Rs.1.6-1.9 lakh/MW/month in Nov-25 to ~Rs.3.3-3.4 lakh in Apr-May-26 (CESC, PSPCL), alongside the lithium spike and the cut in China’s export rebate, and have since settled at ~Rs.2.3-2.4 lakh in recent awards (Exhibit 4). With lithium now falling back, are tariffs likely to soften further towards earlier levels, or has bidding become more disciplined?', { keepNext: true }));
C.push(cap('Exhibit 4: India 2-hour standalone BESS tariffs by tender, last 18 months (Rs. lakh/MW/month)'));
C.push(image('chart_3_india_2h_tariffs.png', 567, 212));
C.push(source('Source: Avendus Spark Research'));
C.push(q('Is there a risk of cancellations or renegotiation, either among late-2025 awards bid at ~Rs.1.6-1.9 lakh before costs rose, or among higher-tariff awards that discoms may hold back on as battery prices fall and newer tenders come in cheaper? How significant could this be?'));
C.push(q('VGF (viability gap funding) supports ~43 GWh of standalone storage (13.2 GWh in the first tranche and 30 GWh in the second, at Rs.18 lakh/MWh). Once it is used up, can standalone storage compete without support, or will storage shift mainly into FDRE, RTC and solar-plus-storage bids?'));

// ---- 3. MOOWR
C.push(sec('Imports under MOOWR'));
C.push(q('Customs offices have treated BESS inconsistently under MOOWR (Manufacture and Other Operations in Warehouse Regulations): some allow developers to defer customs duty and GST (goods and services tax), while others have rejected or held up applications, leaving a tax burden of ~31% of import value. The Finance Ministry is now considering a uniform approach. How significant is the scheme for the industry, and how could uniform access boost it in the near term?', { keepNext: true }));
C.push(q('CBIC (Central Board of Indirect Taxes and Customs) is examining whether BESS qualifies under MOOWR. Is the outcome likely to allow BESS uniformly, or restrict it, and by when?', { keepNext: true }));
C.push(q('If it is allowed uniformly, how much could it lower capex and tariffs, and would it bring more competition into bidding?'));

// ---- 4. China export-rebate phase-out
C.push(sec('Chinese Export-Rebate Phase-Out'));
C.push(q('China’s export VAT (value-added tax) rebate on batteries, cut from 13% to 9% in Dec-24 and to 6% in Apr-26, goes to zero from 1-Jan-27. With significant spare capacity in China, how much of this is likely to reach Indian buyers, and is it already priced into recent bids at ~Rs.2.3-2.4 lakh? Does it shift any sourcing away from China, towards Korean or other suppliers or domestic assembly?'));

// ---- 5. Indigenous supply chain (power-sector view; company-level detail via auto team)
C.push(sec('Indigenous BESS Supply Chain'));
C.push(q('Local content in grid storage today is largely container assembly, power conversion and energy management systems, with cells imported from China. When are India-made cells likely to be used at scale in grid projects, and will Indian cell makers prioritise EV (electric vehicles) or storage?'));
C.push(q('Domestic content is already required at 20% on VGF projects (Dec-25), a Nov-26 draft extends it to renewable-plus-storage and BESS tenders, and an approved list of battery manufacturers, similar to ALMM (Approved List of Models and Manufacturers) for solar, is under discussion. Is a battery ALMM likely, and by when? What would it mean for project costs and timelines?'));
C.push(q('Taken together (removal of China’s export rebate, the outcome on MOOWR and tighter domestic-content rules), does domestic manufacturing become cost-competitive with imports, and by when, or does India remain largely an assembler of Chinese cells?'));

// ---- 6. Chinese technology / machinery export restrictions
C.push(sec('Chinese Technology and Machinery Export Restrictions'));
C.push(q('China has two sets of export curbs. Since Jul-25, Chinese firms need a licence to share LFP (lithium iron phosphate) cathode and lithium-processing technology. A wider package from Oct-25, on hold until 10-Jan-27, would require licences for cell-making equipment (winding, stacking, formation), high-grade LFP cathode material, graphite anode material, and the machinery and know-how to produce them. Finished LFP cells for grid storage are not covered. Is China likely to extend the hold again, or let the curbs take effect?'));
C.push(q('If the curbs take effect, how much would they delay India’s cell and cathode plans, and are non-Chinese alternatives (Korean, Japanese or European equipment, or in-house development) workable at a reasonable cost? Would this make near-term localisation goals, such as domestic content or a battery ALMM, unrealistic?'));

const PB = { style: BorderStyle.SINGLE, size: 12, space: 24, color: 'auto' };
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
