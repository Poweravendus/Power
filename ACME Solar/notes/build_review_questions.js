// Builds ACME_Review_Questions.docx – questions for the Key Sheet owner, added as the review goes.
// Usage: node build_review_questions.js <out.docx>
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, LevelFormat, AlignmentType } = require('docx');

const F = 'Arial';
const QS = [
  {
    q: 'Debt: for projects where the company gives no debt figure, are we assuming debt = 75% of project cost?',
    rows: 'Rows 40–43, 46–48, 52–54, 58–61 and 79–80.',
    points: [],
  },
  {
    q: 'Capex: the Key Sheet has two capex numbers for each project – which one do we use?',
    rows: 'All under-construction and pipeline projects (rows 40–61).',
    points: [
      'Col T: MW × a generic rate by project type (Key Sheet C101–C105). Debt and equity (cols U, V) are currently worked out on this one.',
      'Col AI: MW × the rate from the company’s Project Data file.',
      'Example, row 40 Surya: col T Rs 27,500 mn vs col AI Rs 25,625 mn.',
    ],
  },
];

const run = (text, o = {}) => new TextRun({ text, font: F, size: o.size || 20, bold: o.bold, italics: o.italics, color: o.color });
const p = (children, para = {}) => new Paragraph({ spacing: { after: 80 }, ...para, children });
const bullet = text => new Paragraph({ numbering: { reference: 'b', level: 0 }, spacing: { after: 40 }, children: [run(text)] });

const body = [
  p([run('ACME Solar – Key Sheet: Questions for Review', { size: 28, bold: true })], { spacing: { after: 160 } }),
];
QS.forEach((x, i) => {
  body.push(p([run(`Q${i + 1}. `, { bold: true }), run(x.q, { bold: true })], { spacing: { before: 160, after: 60 }, keepNext: true }));
  body.push(p([run(x.rows, { italics: true, color: '595959' })], { keepNext: x.points.length > 0 }));
  x.points.forEach(t => body.push(bullet(t)));
});

const doc = new Document({
  styles: { default: { document: { run: { font: F, size: 20 } } } },
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } }, children: body }],
});
Packer.toBuffer(doc).then(b => fs.writeFileSync(process.argv[2], b));
