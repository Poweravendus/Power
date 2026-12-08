// Builds ACME_Project_Check_Notes.docx — running log of the row-by-row check of
// ACME_Solar_Project_List.xlsx. Add a project to ROWS as each row is checked.
// Usage: node build_check_notes.js <out.docx>
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, LevelFormat, AlignmentType } = require('docx');

const F = 'Arial';
const ROWS = [
  {
    title: 'Row 40 – Acme Surya Power (250 MW FDRE, SJVN, Rs 4.38)',
    assumed: [
      'Capex 10–10.5 Cr/MW and CUF 48–49% are from Project Data, not from ACME. The RHP (Jun-24) showed 14.9 Cr/MW and 56% CUF.',
      'Solar 440 MW AC / 638 MWp is from Project Data; ACME does not disclose it.',
      'PPA covers 100% of capacity; tariff type "Fixed (e-RA)" – ACME does not state either.',
      'Debt is 75% of capex; ACME shows debt as tied up but gives no amount.',
    ],
    wrong: [
      'Config (ACME Projects C40) says wind and a BESS at Fatehgarh-I. There is no wind; the BESS is 250 MW / 1,103 MWh at Bikaner (Bikaner-II) and is commissioned (Reg-30, 23-Mar-26).',
      'State (G40) gives only Fatehgarh-II, where the solar is; the BESS is at Bikaner.',
      'Capex: two figures per project – col T (11 Cr/MW, type rate) and col AI (10.25 Cr/MW, Project Data). Not changed.',
    ],
  },
  {
    title: 'Row 41 – Acme Sun Power (320 MW FDRE, SJVN, Rs 4.38)',
    assumed: [
      'Capex 10–10.5 Cr/MW and CUF 48–49% are copied from Surya because Project Data row 4 is blank.',
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed, as for Surya.',
    ],
    wrong: [
      'Config (ACME Projects C41) says wind and a BESS at Fatehgarh-I. There is no wind; the BESS is 300 MW / 1,404 MWh at Bhadla (Bhadla-II) and is fully commissioned (Reg-30, Jun-26).',
      'Capex: two figures (col T vs col AI), as in row 40. Not changed.',
    ],
  },
  {
    title: 'Row 42 – Acme Renewtech (300 MW Hybrid, NTPC, Rs 3.36)',
    assumed: [
      'Solar 435 MWp (DC) is from Project Data; ACME does not disclose it. Solar 300 MW and wind 100 MW are confirmed by ACME (press release, 16-Sep-26).',
      'Capex 6.5–7 Cr/MW and CUF 37–39% are from Project Data. The RHP (Jun-24) showed 8.0 Cr/MW and 39.6% CUF.',
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'Config (ACME Projects C42) says "BESS n.d."; the project has no BESS (Q2 FY27 deck, slide 21: BESS "NA").',
      'Remarks / note AN42 say 133 MW solar commissioned; it is now 250 MW (Reg-30, 26-Nov-26), with 50 MW left.',
      'Capex: two figures – col T Rs 24,000 mn (8 Cr/MW) vs col AI Rs 20,250 mn (6.75 Cr/MW). Not changed.',
    ],
  },
  {
    title: 'Row 43 – Acme Platinum Urja (350 MW FDRE Solar+ESS, SECI, Rs 3.42)',
    assumed: [
      'Solar ~450 MW / 652.5 MWp and BESS ~600 MWh are from Project Data (marked "~"); ACME does not disclose BESS MWh.',
      'Capex 6–6.5 Cr/MW and CUF 35% are from Project Data. The RHP (Jun-24) showed 7.3 Cr/MW and 33% CUF.',
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'COD Feb-27 (col Q) is applied to all 350 MW; ACME gives Feb-27 only for 150 MW (Q1 FY27 deck, slide 18). The other 200 MW is FY28 (Q4 FY26 call).',
      'Capex: two figures – col T Rs 35,000 mn (10 Cr/MW) vs col AI Rs 21,875 mn (6.25 Cr/MW), a gap of Rs 13 bn. Not changed.',
    ],
  },
];

const p = (text, opts = {}) => new Paragraph({ spacing: { after: 60 }, ...opts.para,
  children: [new TextRun({ text, font: F, size: opts.size || 18, bold: opts.bold, italics: opts.italics, color: opts.color })] });
const bullet = text => new Paragraph({ numbering: { reference: 'b', level: 0 }, spacing: { after: 40 },
  children: [new TextRun({ text, font: F, size: 18 })] });

const body = [
  p('ACME Solar – Project List Check Notes', { size: 28, bold: true, para: { spacing: { after: 80 } } }),
  p('This is a running log of the row-by-row check of ACME_Solar_Project_List.xlsx (Key Sheet). For each project it lists what is assumed or not reported by ACME, and what was found wrong. It leaves out capacity splits scaled pro-rata (as the file already states) and commissioning delays.',
    { italics: true, color: '595959', para: { spacing: { after: 160 } } }),
];
for (const r of ROWS) {
  body.push(p(r.title, { size: 20, bold: true, para: { spacing: { before: 160, after: 60 }, keepNext: true } }));
  body.push(p('Assumed / not reported', { bold: true, para: { keepNext: true } }));
  r.assumed.forEach(t => body.push(bullet(t)));
  body.push(p('Wrong', { bold: true, para: { keepNext: true, spacing: { before: 60, after: 60 } } }));
  r.wrong.forEach(t => body.push(bullet(t)));
}

const doc = new Document({
  styles: { default: { document: { run: { font: F, size: 18 } } } },
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1080, bottom: 1080, left: 1080, right: 1080 } } }, children: body }],
});
Packer.toBuffer(doc).then(b => fs.writeFileSync(process.argv[2], b));
