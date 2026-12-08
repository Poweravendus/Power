// Builds ACME_Review_Questions.docx – questions for the Key Sheet owner, added as the review goes.
// Usage: node build_review_questions.js <out.docx>
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, LevelFormat, AlignmentType, ExternalHyperlink } = require('docx');

const F = 'Arial';
const QS = [
  'Debt: for projects where the company gives no debt figure, are we assuming debt = 75% of project cost?',
  'Capex: the Key Sheet has two capex numbers for each project – which one do we use? (Our calculation at Rs 11 Cr/MW for FDRE, 10 for Solar+ESS, 8 for Hybrid, 3.5 for Solar – or the company’s Project Data figure?)',
  { q: 'Partially commissioned assets: in Renewtech, Sigma NHPC, Sigma Tata, Hybrid Urja, Greentech Seventh, Surya and Sun, part of the capacity or the BESS portion is already commissioned with COD declared (management says these are earning revenue), but the Key Sheet shows each whole project as under construction with one future COD. Should the commissioned part be split into its own row with its actual COD, and the balance kept as UC?',
    note: 'Revenue is confirmed by management only for projects partly live by 4-Nov-26 (Surya, Sun, Renewtech, Sigma NHPC, Greentech Seventh). Sigma Tata and Hybrid Urja BESS came on in late November – COD declared, revenue not separately confirmed.',
    sources: [
      { t: 'Renewtech (row 42): 250.05 MW of 300 MW solar commissioned, CODs 14-Sep to 28-Nov-26 – Reg-30, 26-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/26.11.2026_Regulation_30_Update_on_commissioning_of_Solar_component_of_the_Hybrid_Power_Project.pdf' },
      { t: 'Sigma NHPC (row 46): first 57.69 MW of FDRE capacity, COD 21-Nov-26 – Reg-30, 19-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/19.11.2026_Regulation_30_Commissioning_of_Firm_and_Dispatchable_Renewable_Energy_FDRE_Project.pdf' },
      { t: 'Sigma NHPC (row 46): BESS 882.585 of 1,069 MWh, latest COD 2-Dec-26 – Reg-30, 30-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/30.11.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project.pdf' },
      { t: 'Sigma Tata (row 47): BESS 148.645 MWh, COD 22-Nov-26 – Reg-30, 20-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/20.11.2026_Regulation_30_Commissioning_of_Battery_Energy_Storage_Systems_BESS_Project.pdf' },
      { t: 'Sigma Tata (row 47): BESS +60.387 MWh (full 209 MWh), COD 26-Nov-26 – Reg-30, 25-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/25.11.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project_2.pdf' },
      { t: 'Hybrid Urja (row 45): BESS 255.12 of 1,120 MWh, COD 27-Nov-26 – Reg-30, 26-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/26.11.2026_Regulation_30_Commissioning_of_Battery_Energy_Storage_Systems_BESS_Project.pdf' },
      { t: 'Greentech Seventh (row 50): Kelan BESS 1,128.48 MWh, COD 6-Dec-26 – Reg-30, 4-Dec-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/04.12.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project.pdf' },
      { t: 'Greentech Seventh (row 50): Sanawara BESS 211.84 MWh, COD 29-Nov-26 – Reg-30, 27-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/27.11.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project.pdf' },
      { t: 'Sun (row 41): BESS fully commissioned, 300 MW / 1,404.32 MWh, COD 14-Jun-26 – Reg-30, 12-Jun-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/Update-on-commissioning-of-additional-capacity-of-BESS-project-in-Rajasthan.pdf' },
      { t: 'Surya (row 40): BESS 1,103 MWh commissioned at Bikaner-II by Q1 FY27 – Q1 FY27 deck, slide 18', u: 'https://www.acmesolar.in/assets/pdf/Results-and-Presentations/Investors-Presentation/Q1_FY_27_Investor_Presentation.pdf' },
      { t: 'Surya, Sun: BESS “Commissioned”, solar “Under installation”; Renewtech, Sigma, Greentech Seventh “Partially Commissioned” – Q2 FY27 deck, slide 21', u: 'https://www.acmesolar.in/assets/pdf/Results-and-Presentations/Investors-Presentation/Q2_FY_27_Investor_Presentation.pdf' },
      { t: 'Revenue: partially commissioned projects (excl. Suryodaya) “are under PPAs and … generating revenues” – Q2 FY27 earnings call, 4-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Webcasts-and-Transcripts/04.11.2026_Q2_FY27_Earning_Call_Transcript.pdf' },
    ] },
  { q: 'Phased project – Urja One SECI (row 48): first 190 MW Sep-26, second 190 MW has its own PPA with SCOD 27-Feb-28, but the Key Sheet has all 380 MW at Sep-26 (Mar-27 after the 6-month delay – still 11 months before the second part’s SCOD). Should the second 190 MW get its own row and date?',
    sources: [
      { t: 'Urja One SECI: first 190 MW Sep-26 onwards – Q1 FY27 deck, slide 18', u: 'https://www.acmesolar.in/assets/pdf/Results-and-Presentations/Investors-Presentation/Q1_FY_27_Investor_Presentation.pdf' },
      { t: 'Urja One SECI: second 190 MW PPA, SCOD 27-Feb-28, tariff Rs 4.72 – Reg-30, 19-Feb-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/19.02.2026_ACME_Urja_One_Private_Limited_has_executed_a_PPA_with_SECI_Limited_to_set_up_a_190_MW_Hybrid_Power_Project.pdf' },
    ] },
  { q: 'Placeholder CODs: on Greentech Twenty, Alpha, Marigold NTPC and Greentech Sixteen the Key Sheet uses placeholder CODs (Sep-28 / Mar-29, i.e. Mar-29 / Sep-29 after our 6-month delay) set before the PPAs were signed. The signed PPAs give dates 11–21 months earlier. Should we use the PPA dates (plus our 6-month delay)?',
    sources: [
      { t: 'Greentech Twenty (row 54): SCSD 6-Apr-28 – PPA filing, 16-Oct-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/16.10.2026_Execution_of_Power_Purchase_Agreement.pdf' },
      { t: 'Marigold NTPC (row 60): SCSD 30-Jun-28 – PPA filing, 28-Oct-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/28.10.2026_Regulation_30_Execution_of_Power_Purchase_Agreement.pdf' },
      { t: 'Greentech Sixteen (row 61): SCOD 31-Dec-27 – PPA filing, 16-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/16.11.2026_Execution_of_Power_Purchase_Agreement.pdf' },
      { t: 'Alpha (row 58): SCSD 30-Jun-28 – PPA filing, 18-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/18.11.2026_Execution_of_Power_Purchase_Agreement.pdf' },
    ] },
];

const run = (text, o = {}) => new TextRun({ text, font: F, size: o.size || 20, bold: o.bold, italics: o.italics, color: o.color });
const p = (children, para = {}) => new Paragraph({ spacing: { after: 80 }, ...para, children });
const bullet = text => new Paragraph({ numbering: { reference: 'b', level: 0 }, spacing: { after: 40 }, children: [run(text)] });

const body = [
  p([run('ACME Solar – Key Sheet: Questions for Review', { size: 28, bold: true })], { spacing: { after: 160 } }),
];
QS.forEach((x, i) => {
  const q = typeof x === 'string' ? x : x.q;
  body.push(p([run(`Q${i + 1}. `, { bold: true }), run(q)], { spacing: { before: 120, after: 80 } }));
  if (x.note) body.push(p([run(x.note, { italics: true, color: '595959', size: 18 })], { indent: { left: 360 } }));
  if (x.sources) {
    body.push(p([run('Sources:', { bold: true, size: 18 })], { indent: { left: 360 }, spacing: { after: 40 }, keepNext: true }));
    x.sources.forEach(sr => body.push(new Paragraph({ numbering: { reference: 'b', level: 0 }, spacing: { after: 30 },
      children: [run(sr.t + ' – ', { size: 18 }), new ExternalHyperlink({ link: sr.u, children: [new TextRun({ text: 'link', style: 'Hyperlink', font: F, size: 18 })] })] })));
  }
});

const doc = new Document({
  styles: { default: { document: { run: { font: F, size: 20 } } } },
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } }, children: body }],
});
Packer.toBuffer(doc).then(b => fs.writeFileSync(process.argv[2], b));
