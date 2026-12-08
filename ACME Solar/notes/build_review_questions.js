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
  { q: 'Disclosed debt vs capex: where ACME has disclosed the project loan, it is 84–108% of our capex (Venus 95%, Hybrid Urja 108%, Urja One NHPC 99%, Greentech Seventh 94%, Renewtech Sixth 84%) – do we use the disclosed loan instead of 75%, and does this mean the Project Data capex is too low?',
    note: 'Suggestion: use the disclosed loan in col W (Renewtech Sixth is blank – fill Rs 15,710 mn) and check capex as loan ÷ 75%; ACME itself puts Urja One NHPC at ~Rs 3,700 Cr (14.8 Cr/MW) vs 13.5–14 in Project Data. Hybrid Urja’s Rs 31,080 mn is our own split of a combined Rs 7,000 Cr (with Venus).',
    sources: [
      { t: 'Venus (row 44): SBI Rs 3,892 Cr – press release, 11-Sep-25', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/11-09-2025_Reg-30-Intimation-Press-Release-Project-funding-400-MW-FDRE-project.pdf' },
      { t: 'Urja One NHPC (row 49): capex ~Rs 3,700 Cr – press release, 30-Jan-26', u: 'https://www.acmesolar.in/assets/pdf/press-release/30.01.2026_ACME_Solar_signs_PPA_for_NHPC_Ltds_250_MW_ISTS_Connected_FDRE_Tranche_VI_project.pdf' },
      { t: 'Urja One NHPC (row 49): PFC Rs 3,404.57 Cr – press release, 29-Jul-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/29.07.2026_Press_Release_ACME_Solar_raises_INR_3404.57_crore_project_funding_for_ACME_Urja_One_250_MW_FDRE_Project_from_Power_Finance_Corporation_Limited.pdf' },
      { t: 'Greentech Seventh (row 50): REC Rs 2,646.64 Cr – press release, 16-Jul-26', u: 'https://www.acmesolar.in/assets/pdf/press-release/16.07.2026_Regulation_30_Press_Release_ACME_Solar_raises_INR_2646.64_crore_project_funding_for_450MW_1800MWh_FDRE_Project_from_REC_Ltd.pdf' },
      { t: 'Renewtech Sixth (row 51): IIFCL Rs 1,571 Cr – press release, 27-Aug-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/27.08.2026_Press_Release_ACME_Solar_raises_INR_1,571_crore_project_funding_from_IIFCL_for_ACME_Renewtech_Sixth_300_MW_Assured_Peak_Power_Project.pdf' },
    ] },
  { q: 'Tariffs: three signed PPAs have a different tariff from the Key Sheet – Alpha Rs 3.21 (sheet 3.32), Marigold NTPC Rs 4.37 (sheet 4.70, also BESS rows 92–93), Urja One SECI second 190 MW Rs 4.72 (sheet 4.73). Should we switch to the signed-PPA tariffs?',
    sources: [
      { t: 'Alpha (row 58): Rs 3.21 – PPA filing, 18-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/18.11.2026_Execution_of_Power_Purchase_Agreement.pdf' },
      { t: 'Marigold NTPC (row 60): Rs 4.37 – PPA filing, 28-Oct-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/28.10.2026_Regulation_30_Execution_of_Power_Purchase_Agreement.pdf' },
      { t: 'Urja One SECI (row 48): second 190 MW Rs 4.72 – Reg-30, 19-Feb-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/19.02.2026_ACME_Urja_One_Private_Limited_has_executed_a_PPA_with_SECI_Limited_to_set_up_a_190_MW_Hybrid_Power_Project.pdf' },
    ] },
  { q: 'BESS size: where ACME has filed the actual contracted BESS, it is ~10% below the Project Data figure – Hybrid Urja 1,120 vs 1,232 MWh, Greentech Seventh 1,800 vs 2,000, Greentech Twenty 1,200 vs 1,333. Which do we use – Project Data or the filed size?',
    note: 'Both are company numbers; the filings are later and tied to the signed PPAs. Installed MWh is higher (e.g. Hybrid Urja 1,316, Greentech Seventh 2,385), so Project Data may be a mix of the two.',
    sources: [
      { t: 'Hybrid Urja (row 45): 280 MW / 1,120 MWh contracted, 1,316 installed – Reg-30, 26-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/26.11.2026_Regulation_30_Commissioning_of_Battery_Energy_Storage_Systems_BESS_Project.pdf' },
      { t: 'Greentech Seventh (row 50): 450 MW / 1,800 MWh in two PPAs (Kelan 1,200 + Sanawara 600) – press release, 12-Mar-26', u: 'https://www.acmesolar.in/assets/pdf/press-release/12.03.2026_Reg30_ACME_PPA_450MW_1800MWh.pdf' },
      { t: 'Greentech Twenty (row 54): 300 MW / 1,200 MWh – press release, 19-Oct-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/19.10.2026_Press_Release_ACME_Solar_signs_PPA_for_300_MW_1200_MWh_assured_peak_supply_SECI_FDRE_Project_at_INR_6_per_unit.pdf' },
    ] },
  { q: 'BESS section (rows 66–97): no formula reads it and it disagrees with col AD (9 projects “n.d.” though Project Data has the MWh, Sanawara 600 MWh missing, Sun 1,409 vs filed 1,404, Alpha shown with no BESS, signed PPAs still under “LoA”) – do we link it to col AD or delete it?',
    note: 'Suggestion: keep one BESS number per project (col AD) and have the BESS section read from it.' },
  { q: 'Standalone BESS – Greentech Ninth and Tenth (rows 79–80, 450 + 100 MWh): they exist only in the BESS section, with our own MW (2-hour), capex (Rs 9.3 mn/MWh = Rs 5,115 mn) and COD (Mar-27) – does the model pick them up anywhere, and are those assumptions OK?' },
  { q: 'Summary tables: “Total” leaves out the pipeline (7,300 vs 8,370 MW), the UC/pipeline split is from the Q2 deck (now UC 5,380 MW, 5,080 PPA-signed; only Omega is LoA), there are four different BESS totals, the check cells are text only, and the waterfall UC bar is a plug (3,760 MW still to build, not 3,460) – should we rebuild the summary from the project rows?',
    note: 'Suggestion: Total = Operational + UC + pipeline; move Alpha, Marigold NTPC and Greentech Sixteen to UC; one BESS total from col AD; real check formulas (sum of rows − subtotal = 0).',
    sources: [
      { t: 'PPA-signed 5,080 MW of 5,380 MW under construction – ACME Key Business Update, 1-Dec-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/01.12.2026_Press_Release_ACME_Solar_Key_Business_Update.pdf' },
    ] },
  { q: 'Operational plants: the Key Sheet has no CUF, generation, capex or debt for the 31 operational plants (2,990 MW) – where does the model take these from? And for Nirosha (12-year PPA ending 2028), do we assume renewal at the same tariff or merchant after 2028?' },
  { q: 'Small fixes – OK to correct? Gujarat tariff is text, make it 5.00 (live, year 15); Nirosha label “flat 25 yrs” vs 12-year PPA; Marigold REMCL note AN53 says PPA Oct-26 (signed 26-Aug-26); Greentech Sixteen PPA runs 25 years from signing (16-Nov-26), not from COD.',
    sources: [
      { t: 'Marigold REMCL (row 53): PPA with NF Railway – Reg-30, 26-Aug-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/26.08.2026_Regulation_30_Execution_of_Power_Purchase_Agreement.pdf' },
      { t: 'Greentech Sixteen (row 61): term 25 years from PPA signing – PPA filing, 16-Nov-26', u: 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/16.11.2026_Execution_of_Power_Purchase_Agreement.pdf' },
    ] },
  { q: 'Assumptions to confirm: Renewtech Fifth = Project Data “Renewtech Second” and Greentech Sixteen = “Renewtech Fourth” (names differ); Omega CUF (not in Project Data); Surya BESS 245.5 MW (media); Suryodaya BESS price (no long-term PPA); UC BESS MW = MWh ÷ 4 hours – OK?' },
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
