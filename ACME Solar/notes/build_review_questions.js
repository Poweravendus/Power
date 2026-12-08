// Builds ACME_Review_Questions.docx – questions for the Key Sheet owner, added as the review goes.
// Usage: node build_review_questions.js <out.docx>
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, LevelFormat, AlignmentType } = require('docx');

const F = 'Arial';
const QS = [
  'Debt: for projects where the company gives no debt figure, are we assuming debt = 75% of project cost?',
  'Capex: the Key Sheet has two capex numbers for each project – which one do we use? (Our calculation at Rs 11 Cr/MW for FDRE, 10 for Solar+ESS, 8 for Hybrid, 3.5 for Solar – or the company’s Project Data figure?)',
  'Partially commissioned projects: the whole project is kept in under-construction with one COD (e.g. Renewtech row 42: all 300 MW from Sep-27). Should capacity already commissioned start earning from its actual COD (Renewtech 250 MW solar since Sep–Nov-26, Sigma 100 MW solar since Nov-26)? Suggestion: split each such project into two rows in the UC section – the commissioned part with its actual COD, and the balance as UC.',
];

const run = (text, o = {}) => new TextRun({ text, font: F, size: o.size || 20, bold: o.bold, italics: o.italics, color: o.color });
const p = (children, para = {}) => new Paragraph({ spacing: { after: 80 }, ...para, children });
const bullet = text => new Paragraph({ numbering: { reference: 'b', level: 0 }, spacing: { after: 40 }, children: [run(text)] });

const body = [
  p([run('ACME Solar – Key Sheet: Questions for Review', { size: 28, bold: true })], { spacing: { after: 160 } }),
];
QS.forEach((q, i) => {
  body.push(p([run(`Q${i + 1}. `, { bold: true }), run(q)], { spacing: { before: 120, after: 80 } }));
});

const doc = new Document({
  styles: { default: { document: { run: { font: F, size: 20 } } } },
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } }, children: body }],
});
Packer.toBuffer(doc).then(b => fs.writeFileSync(process.argv[2], b));
