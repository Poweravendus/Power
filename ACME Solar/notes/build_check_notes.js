// Builds ACME_Project_Check_Notes.docx — running log of the row-by-row check of
// ACME_Solar_Project_List.xlsx. Add a project to ROWS as each row is checked.
// Usage: node build_check_notes.js <out.docx>
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, LevelFormat, AlignmentType } = require('docx');

const F = 'Arial';
const ROWS = [
  {
    title: 'Operational plants (Key Sheet rows 6–36, 2,990 MW)',
    assumed: [
      'No CUF, generation, capex or debt for operational plants on the Key Sheet (cols Q–AM are blank). Whatever the model uses for operational generation comes from somewhere else or is our assumption.',
      'Nirosha (row 24): PPA is 12 years, ending 2028, "renewable for another 13 years". The renewal and its tariff are not reported, so anything after 2028 is our assumption.',
      'PPA end year (col M) = final-phase COD year + tenor. Earlier phases end up to a year sooner (e.g. Raisar 272 MW from Dec-24). Small, and ACME gives only the COD.',
    ],
    wrong: [
      'Row 24 Nirosha: tariff type says "Fixed, flat 25 yrs" but the PPA is 12 years (col L) – the label contradicts the term.',
      'Row 6 Gujarat: tariff is text ("15.00 (yr 1-12) / 5.00 (yr 13-25)"), so a formula cannot read it. The plant is in year 15, so the live tariff is 5.00; the deck’s 3.41 weighted average only ties (3.40) if 5.00 is used.',
    ],
    ok: [
      'Capacity, offtaker, tariff, COD and PPA tenor for all 31 plants match the Q2 FY27 deck (printed slides 27–28). Eco Clean’s stake (Pokhran Solar 51% + ASHL 49%) matches the FY26 Annual Report.',
      'Definition point: 2,990 MW excludes ~350 MW of solar already live on UC projects (Renewtech 250.05, Sigma 100.02). ACME’s 1-Dec-26 figure is ~3,340 MW operational.',
    ],
  },
  {
    title: 'Row 40 – Acme Surya Power (250 MW FDRE, SJVN, Rs 4.38)',
    assumed: [
      'PPA covers 100% of capacity; tariff type "Fixed (e-RA)" – ACME does not state either.',
      'Debt is 75% of capex; ACME shows debt as tied up but gives no amount.',
    ],
    wrong: [
      'Config (ACME Projects C40) says wind and a BESS at Fatehgarh-I. There is no wind; the BESS is 250 MW / 1,103 MWh at Jaimalsar, Bikaner (Bikaner-II) and is live (Reg-30 filings from 23-Mar-26; Q1 FY27 deck shows 1,103 MWh commissioned).',
      'State (G40) gives only Fatehgarh-II, where the solar is; the BESS is at Bikaner.',
      'Capex: two figures per project – col T (11 Cr/MW, type rate) and col AI (10.25 Cr/MW, Project Data). Not changed.',
    ],
  },
  {
    title: 'Row 41 – Acme Sun Power (320 MW FDRE, SJVN, Rs 4.38)',
    assumed: [
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'Config (ACME Projects C41) says wind and a BESS at Fatehgarh-I. There is no wind; the BESS is 300 MW / 1,404 MWh at Bhadla (Bhadla-II) and is fully commissioned (Reg-30, Jun-26).',
      'Capex: two figures (col T vs col AI), as in row 40. Not changed.',
    ],
  },
  {
    title: 'Row 42 – Acme Renewtech (300 MW Hybrid, NTPC, Rs 3.36)',
    assumed: [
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
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'COD Feb-27 (col Q) is applied to all 350 MW; ACME gives Feb-27 only for 150 MW (Q1 FY27 deck, slide 18). The other 200 MW is FY28 (Q4 FY26 call).',
      'Capex: two figures – col T Rs 35,000 mn (10 Cr/MW) vs col AI Rs 21,875 mn (6.25 Cr/MW), a gap of Rs 13 bn. Not changed.',
    ],
  },
  {
    title: 'Row 44 – Acme Venus Urja (400 MW FDRE, NHPC, Rs 4.64)',
    assumed: [
      'COD Mar-28 (col Q) comes from a general call remark ("UC portfolio commissioned by FY28"); ACME gives no date for this project.',
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'Debt vs capex do not fit: SBI loan Rs 38,920 mn (press release 11-Sep-25) = 9.7 Cr/MW, while model capex is 10.25 Cr/MW. At 75% debt, the loan implies capex of ~13 Cr/MW.',
      'Config (ACME Projects C44) says solar+wind+BESS; wind is not disclosed anywhere.',
      'Capex: two figures – col T Rs 44,000 mn vs col AI Rs 41,000 mn. Not changed.',
    ],
  },
  {
    title: 'Row 45 – Acme Hybrid Urja (280 MW FDRE, NHPC, Rs 4.64)',
    assumed: [
      'Debt tied up Rs 31,080 mn (col W) is derived: Rs 7,000 Cr for 680 MW (Q2 FY26 call) less Venus Rs 3,892 Cr. ACME does not give the split.',
      'COD Mar-28 from the same general call remark as Venus.',
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'Debt Rs 31,080 mn is higher than model capex Rs 28,700 mn (11.1 vs 10.25 Cr/MW).',
      'BESS: model 1,232 MWh (scaled from Surya); ACME discloses 280 MW / 1,120 MWh contracted (1,316 MWh installed) (Reg-30, 26-Nov-26).',
      'BESS 63.78 MW / 255 MWh already commissioned, COD 27-Nov-26, but ACME Projects col H still says "N" (should be "Partial", as for Sigma).',
      'State (G45) n.d.; ACME gives Mehar Nagar, Pokaran, Jaisalmer, Rajasthan (Reg-30, 26-Nov-26).',
      'Stake entity says ASHL direct; the shares are held through ACME Sun Power since 4-Jan-25 (FY26 Annual Report). Still 100% owned.',
      'Config (ACME Projects C45) says solar+wind+BESS; wind is not disclosed.',
      'Capex: two figures – col T Rs 30,800 mn vs col AI Rs 28,700 mn. Not changed.',
    ],
  },
  {
    title: 'Row 46 – ACME Sigma Urja (250 MW FDRE, NHPC, Rs 4.56)',
    assumed: [
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'Mgmt COD Aug-26 (col Q) is out of date. BESS phases began 2-Oct-26; first 57.69 MW of FDRE contracted capacity has COD 21-Nov-26 (Reg-30, 19-Nov-26); ACME expects the full solar component within six months of 1-Dec-26 (~May-27).',
      'State (G46) says Madhya Pradesh (Neemuch). The plant is at Kharnai/Neemri, Rawatbhata, Chittorgarh, Rajasthan, connected to the Neemuch pooling station (Reg-30 filings).',
      'Note AN46 says 664 MWh BESS live; it is now 882.6 MWh of 1,069 MWh discharge (Reg-30, 30-Nov-26).',
      'Config (ACME Projects C46) says solar+wind+BESS; wind is not disclosed. ACME reports 100 MW solar + 265 MWh BESS for the first 57.69 MW.',
      'Capex: two figures – col T Rs 27,500 mn vs col AI Rs 25,625 mn. Not changed.',
    ],
  },
  {
    title: 'Row 47 – ACME Sigma Urja (50 MW FDRE, Tata Power-D, Rs 4.43)',
    assumed: [
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'Mgmt COD Aug-26 (col Q) is out of date. BESS 50 MW / 209 MWh fully commissioned in two phases, CODs 22-Nov-26 and 26-Nov-26 (Reg-30, 20-Nov and 25-Nov-26); solar timing not disclosed.',
      'State (G47): Rajasthan (Chittorgarh), not Madhya Pradesh – same site as row 46.',
      'Config (ACME Projects C47) says solar+wind+BESS; wind is not disclosed.',
      'Capex: two figures – col T Rs 5,500 mn vs col AI Rs 5,125 mn. Not changed.',
    ],
  },
  {
    title: 'Row 48 – Acme Urja One (380 MW FDRE/Hybrid with peak, SECI, Rs 4.73)',
    assumed: [
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'COD Sep-26 (col Q) is applied to all 380 MW. ACME gives Sep-26 only for the first 190 MW (Q1 FY27 deck, slide 18); the second 190 MW has SCOD 27-Feb-28 (Reg-30, 19-Feb-26).',
      'No commissioning has been filed for the first 190 MW as of 8-Dec-26, so Sep-26 is already missed.',
      'Tariff: second 190 MW PPA is Rs 4.72 (Reg-30, 19-Feb-26) vs Rs 4.73 used for all 380 MW. Small.',
      'Capex: two figures – col T Rs 41,800 mn vs col AI Rs 45,600 mn. Not changed.',
    ],
  },
  {
    title: 'Row 49 – Acme Urja One (250 MW FDRE, NHPC, Rs 4.33)',
    assumed: [
      'COD Mar-28 (col Q) comes from the general call remark ("UC portfolio commissioned by FY28"); ACME gives no date for this project.',
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'Capex: ACME press release (30-Jan-26) says ~Rs 3,700 Cr (14.8 Cr/MW); Project Data gives 13.5–14 Cr/MW (col AI Rs 34,375 mn). Col T Rs 27,500 mn is a third figure. Not changed.',
      'Debt vs capex: PFC loan Rs 34,046 mn (press release 29-Jul-26) is 99% of col AI capex.',
      'State (G49) n.d.; ACME gives Fatehgarh-II, Jaisalmer, Rajasthan and Jamkhambhaliya, Devbhumi Dwarka, Gujarat (press release 29-Jul-26).',
    ],
  },
  {
    title: 'Row 50 – ACME Greentech Seventh (450 MW assured peak, SJVN, Rs 6.74)',
    assumed: [
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'BESS: model 2,000 MWh (Project Data). ACME reports 450 MW / 1,800 MWh discharge (2,385 MWh installed) in two PPAs: 300 MW / 1,200 MWh at Kelan, Bikaner (Bikaner-III) and 150 MW / 600 MWh at Sanawara, Jaisalmer (Fatehgarh-I) (press release 12-Mar-26; Reg-30, 27-Nov-26).',
      'BESS commissioned so far: ~1,340 MWh of 1,800 (Kelan 1,128 MWh to 6-Dec-26; Sanawara 212 MWh, COD 29-Nov-26). Note AN50 (781 MWh) is out of date.',
      'State (G50) n.d.; it is Rajasthan (Bikaner and Jaisalmer).',
      'Debt vs capex: REC loan Rs 26,466 mn (press release 16-Jul-26) is 94% of col AI capex Rs 28,125 mn.',
      'Capex: two figures – col T Rs 45,000 mn vs col AI Rs 28,125 mn (gap Rs 17 bn). Not changed.',
    ],
  },
  {
    title: 'Row 51 – ACME Renewtech Sixth (300 MW assured peak, SECI, Rs 6.28)',
    assumed: [
      'COD Mar-28 (col Q) comes from the general call remark ("UC portfolio commissioned by FY28"); ACME gives no date for this project.',
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'Debt tied up (col W) shows n.d.; ACME disclosed IIFCL Rs 1,571 Cr = Rs 15,710 mn (press release 27-Aug-26), 84% of col AI capex.',
      'State (G51) n.d.; ACME says Rajasthan (same press release).',
      'Config (ACME Projects C51) says solar+wind+BESS; ACME describes solar + BESS only.',
      'Capex: two figures – col T Rs 33,000 mn vs col AI Rs 18,750 mn (gap Rs 14 bn). Not changed.',
    ],
  },
  {
    title: 'Row 52 – ACME Renewtech Fifth (300 MW Hybrid, SECI, Rs 3.25)',
    assumed: [
      'Solar/wind split, capex and CUF are scaled from Project Data row 17 "Renewtech Second" – the name differs, so the match to Renewtech Fifth is our assumption.',
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'COD Mar-28 (col Q) is a general assumption; ACME discloses the scheduled supply date: 30-Jun-28 (Reg-30, 21-Jul-26).',
      'Capex: two figures – col T Rs 24,000 mn vs col AI Rs 20,250 mn. Not changed.',
    ],
  },
  {
    title: 'Row 53 – ACME Marigold Urja (130 MW RTC/FDRE, NF Railway via REMCL, Rs 4.35)',
    assumed: [
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'COD Sep-28 (col Q) was assumed as PPA + 24 months; ACME discloses the scheduled supply date: 25-Feb-29 (Reg-30, 26-Aug-26).',
      'Note AN53 says PPA signed Oct-26; it was signed with Northeast Frontier Railway on 26-Aug-26 (Reg-30).',
      'Capex: two figures – col T Rs 14,300 mn (11 Cr/MW) vs col AI Rs 30,550 mn (23.5 Cr/MW, Project Data). Here col T is Rs 16 bn too low. Not changed.',
    ],
  },
  {
    title: 'Row 54 – ACME Greentech Twenty (300 MW assured peak, SECI, Rs 6.00)',
    assumed: [
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'COD Sep-28 (col Q) was assumed as PPA + 24 months; ACME discloses the scheduled supply date: 6-Apr-28 (Reg-30, 16-Oct-26).',
      'BESS: model 1,333 MWh (scaled from Greentech Seventh); ACME reports 300 MW / 1,200 MWh (press release 19-Oct-26).',
      'Config (ACME Projects C56) says solar+wind+BESS; wind is not disclosed.',
      'Capex: two figures – col T Rs 33,000 mn vs col AI Rs 18,750 mn (gap Rs 14 bn). Not changed.',
    ],
  },
  {
    title: 'Pipeline – general',
    assumed: [
      'All four pipeline rows use COD Mar-29 as a placeholder (col Q).',
    ],
    wrong: [
      'Three of the four have since signed PPAs (Alpha, Marigold NTPC, Greentech Sixteen), so only Omega Urja is still LoA-only. ACME: PPA-signed 5,080 MW of 5,380 MW under construction (1-Dec-26 update).',
    ],
  },
  {
    title: 'Row 58 – Acme Alpha Renewables (150 MW Hybrid, NTPC)',
    assumed: [
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'Tariff: model Rs 3.32 (Q2 FY27 deck, LoA); signed PPA is Rs 3.21 (Reg-30, 18-Nov-26).',
      'COD Mar-29 placeholder; ACME discloses the scheduled supply date: 30-Jun-28 (same filing).',
      'Capex: two figures – col T Rs 12,000 mn vs col AI Rs 12,750 mn. Not changed.',
    ],
  },
  {
    title: 'Row 59 – Acme Omega Urja (300 MW Solar, SJVN, Rs 2.52)',
    assumed: [
      'PPA not signed yet; COD Mar-29 is a placeholder. CUF is not given in Project Data (n.a.).',
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'Capex: two figures – col T Rs 10,500 mn (3.5 Cr/MW) vs col AI Rs 12,000 mn (4 Cr/MW). Not changed.',
    ],
  },
  {
    title: 'Row 60 – Acme Marigold Urja (400 MW FDRE, NTPC)',
    assumed: [
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'Tariff: model Rs 4.70 (Q2 FY27 deck, LoA); signed PPA is Rs 4.37 (Reg-30, 28-Oct-26) – 7% lower.',
      'COD Mar-29 placeholder; ACME discloses the scheduled supply date: 30-Jun-28 (same filing).',
      'Config (ACME Projects C63) says solar+wind+BESS; wind is not disclosed.',
      'Capex: two figures – col T Rs 44,000 mn vs col AI Rs 41,000 mn. Not changed.',
    ],
  },
  {
    title: 'Row 61 – Acme Greentech Sixteen (220 MW Solar+BESS, MPPMCL/RUMSL, Morena, Rs 2.764)',
    assumed: [
      'Configuration, capex and CUF are taken from Project Data row 33 "Renewtech Fourth" (220 MW) – the name differs, so the match is our assumption.',
      'PPA covers 100% of capacity; tariff type and the 75% debt share are assumed.',
    ],
    wrong: [
      'COD Mar-29 placeholder; ACME discloses SCOD 31-Dec-27 (Reg-30, 16-Nov-26).',
      'PPA term runs 25 years from PPA signing (16-Nov-26), not from COD (same filing).',
      'Capex: two figures – col T Rs 22,000 mn vs col AI Rs 14,300 mn. Not changed.',
    ],
  },
  {
    title: 'BESS section (rows 66–97) – general',
    assumed: [
      'BESS timing (col Q) is a placeholder for every UC project (Dec-26 or Mar-27, pipeline Mar-29) and is not linked to the generation-row COD.',
    ],
    wrong: [
      'No formula in the workbook reads rows 70–96, so this section feeds nothing. It is a second set of BESS numbers that does not match col AD of the generation rows (Project Data): Greentech Seventh 1,200 vs 2,000 MWh; Renewtech Sixth and Greentech Twenty 1,200 vs 1,333; Sigma NHPC 1,069 vs 1,100.',
      'Nine projects show "n.d." although Project Data gives the MWh (gen col AD): Platinum 600, Venus 1,760, Hybrid Urja 1,232, Sigma Tata 220, Urja One SECI 1,500, Urja One NHPC 750, Marigold REMCL 1,550, Marigold NTPC 1,760, Greentech Sixteen 500. UC subtotal (5,219 MWh) and pipeline subtotal (0) are therefore understated.',
      'Row 97 says Alpha has no BESS, but Project Data gives Alpha 170.51 MWh.',
      'Commissioned to date (col K) totals 5,313 MWh. ACME filings up to 4-Dec-26 add to ~6,549 MWh (discharge), and ACME states 6.98 GWh (1-Dec-26 update). Col K is stale and misses Hybrid Urja and Sigma Tata.',
    ],
  },
  {
    title: 'Row 70 – Surya BESS (Operational)',
    assumed: [
      'Power 245.536 MW and the full-commissioning date 27-May-26 come from a media report. ACME filings give the project as 250 MW / 1,103.392 MWh; the last filing in our set is 11-May-26 at 947.899 MWh. The Q1 FY27 deck shows 1,103 MWh live at Bikaner-II by Jun-26, so the MWh is supported.',
    ],
    wrong: [
      'Col G says the BESS is at Fatehgarh-I; it is at Jaimalsar, Bikaner (Bikaner-II).',
    ],
  },
  {
    title: 'Row 71 – Sun BESS (Operational)',
    assumed: ['None.'],
    wrong: [
      'MWh 1,409.34 (cols J, K) is the earlier planned size. The final filing (12-Jun-26, COD 14-Jun-26) gives 300 MW / 1,404.32 MWh, so hours are 4.68, not 4.70.',
      'Col G says Fatehgarh-I; it is at Badi Sid, Bap (Bhadla-II).',
    ],
  },
  {
    title: 'Row 72 – Suryodaya BESS (memo)',
    assumed: [
      'No long-term PPA (short-term / peak sales), so any price used for this BESS is our assumption.',
    ],
    wrong: ['None.'],
    ok: [
      '300 MW / 1,354.224 MWh is confirmed by the ACME filing of 27-Aug-26 (COD 29-Aug-26). The sheet cites a media report, but the company filing exists.',
    ],
  },
  {
    title: 'Row 76 – Sigma NHPC BESS',
    assumed: ['None.'],
    wrong: [
      'Commissioned 664.261 MWh is stale: 882.585 MWh (211.03 MW) by COD 2-Dec-26 (Reg-30, 30-Nov-26).',
      'State is Rajasthan (Neemri, Rawatbhata, Chittorgarh), not Madhya Pradesh; Neemuch is only the substation.',
    ],
  },
  {
    title: 'Row 77 – Greentech Seventh BESS',
    assumed: ['None.'],
    wrong: [
      '300 MW / 1,200 MWh covers only the Kelan PPA. The Sanawara (Jaisalmer) 150 MW / 600.166 MWh is left out, so the total is 450 MW / 1,800 MWh.',
      'Commissioned 781.4 MWh is stale: Kelan 1,128.48 (COD 6-Dec-26) plus Sanawara 211.84 = ~1,340 MWh.',
    ],
  },
  {
    title: 'Row 78 – Renewtech Sixth BESS',
    assumed: [
      '300 MW / 1,200 MWh is from a media report (Energy-Storage.News), not an ACME document; timing Mar-27 is a placeholder.',
    ],
    wrong: ['See general: 1,200 vs 1,333 MWh in the generation row.'],
  },
  {
    title: 'Rows 79–80 – Greentech Ninth (450 MWh) and Tenth (100 MWh), standalone BESS, NHPC',
    assumed: [
      'MW = MWh / 2 hours (225 MW and 50 MW) – ACME discloses MWh only.',
      'Capex 9.3 Rs mn/MWh (Rs 4,185 mn and Rs 930 mn), debt 75%, COD Mar-27 – all assumptions; ACME gives no capex or COD.',
    ],
    wrong: [
      'These two SPVs are not in the generation rows, and nothing reads the BESS section, so their capex (Rs 5,115 mn) does not reach the model from the Key Sheet. Check the BESS tab carries them.',
    ],
  },
  {
    title: 'Row 81 – Greentech Twenty BESS',
    assumed: ['None.'],
    wrong: [
      'BESS timing Mar-27 conflicts with the generation row (Sep-28) and the disclosed scheduled supply date 6-Apr-28.',
    ],
  },
  {
    title: 'Row 84 – Hybrid Urja BESS',
    assumed: ['None.'],
    wrong: [
      'Shown as n.d. with 0 commissioned. ACME disclosed 280 MW / 1,120 MWh (1,316 installed), and 63.78 MW / 255.12 MWh commissioned, COD 27-Nov-26 (Reg-30, 26-Nov-26).',
    ],
  },
  {
    title: 'Row 85 – Sigma Tata BESS',
    assumed: ['None.'],
    wrong: [
      'Shown as n.d. with 0 commissioned. ACME disclosed 50 MW / 209 MWh (220 installed), fully commissioned: 148.645 MWh COD 22-Nov-26 plus 60.387 MWh COD 26-Nov-26.',
      'State is Rajasthan (Neemri, Chittorgarh), not Madhya Pradesh.',
    ],
  },
  {
    title: 'Rows 92–93 – Pipeline BESS (Marigold NTPC, Greentech Sixteen)',
    assumed: ['None.'],
    wrong: [
      'Both sit under "LoA awarded, PPA not signed", but both PPAs are signed (Marigold NTPC 28-Oct-26, Greentech Sixteen 16-Nov-26).',
      'Marigold NTPC tariff 4.70 – the signed PPA is 4.37 (the row’s own remark says so).',
      'Timing Mar-29 placeholder vs disclosed 30-Jun-28 (Marigold NTPC) and SCOD 31-Dec-27 (Greentech Sixteen).',
    ],
  },
  {
    title: 'Summary tables (Key Sheet rows 111–174)',
    assumed: [
      'UC BESS MW (H123, 3,620 MW) = Project Data MWh ÷ 4 hours (D128). Where ACME discloses MW the 4-hour figure is higher: Sigma 275 vs 250, Sigma Tata 55 vs 50, Hybrid Urja 308 vs 280, Greentech Seventh 500 vs 450, Renewtech Sixth and Greentech Twenty 333 vs 300.',
      'Operational BESS (846 MW / 3,867 MWh) counts only fully commissioned BESS (Surya, Sun, Suryodaya). ACME counts 6,982 MWh operational (1-Dec-26), because ~2.7 GWh is already live on UC projects. This is a definition choice, but label it.',
    ],
    wrong: [
      'Table 1 "Total" column (rows 111–127) = Operational + UC only. It leaves out the 1,070 MW pipeline and its ~2,430 MWh BESS, so contracted MW shows 7,300, not the 8,370 portfolio.',
      'Tables 1 and 2 use the Q2 deck split (UC 4,310 / pipeline 1,070). ACME’s 1-Dec-26 update: UC 5,380 MW, of which 5,080 PPA-signed; only Omega (300 MW) is still LoA-only.',
      'Table 2 BESS rows (149–152) pull from the BESS section, so UC shows 5,219 MWh and pipeline 0. Table 1 shows UC 13,929 MWh for the same projects. The sheet carries four BESS totals: 9,086 (P139), 17,796 (L124), 20,226 (I174), 20,654 (P141).',
      'The "check vs segment Sub Total (should be 0)" cells (E147, I147, M147, Q136) are text only; no check formula exists.',
      'Waterfall (row 160): the UC bar E160 is a balancing figure (= 5,380 − 1,920). Partially commissioned 1,920 includes Suryodaya’s 300 MW BESS, which is not in the 8,370 generation MW, so generation still to build is 3,760 MW, not 3,460. The deck has the same netting, so the table ties to the deck but should not feed the model.',
    ],
  },
];

const p = (text, opts = {}) => new Paragraph({ spacing: { after: 60 }, ...opts.para,
  children: [new TextRun({ text, font: F, size: opts.size || 18, bold: opts.bold, italics: opts.italics, color: opts.color })] });
const bullet = text => new Paragraph({ numbering: { reference: 'b', level: 0 }, spacing: { after: 40 },
  children: [new TextRun({ text, font: F, size: 18 })] });

const body = [
  p('ACME Solar – Project List Check Notes (final, 8-Dec-26)', { size: 28, bold: true, para: { spacing: { after: 80 } } }),
  p('Notes from the row-by-row check of ACME_Solar_Project_List.xlsx (Key Sheet), covering operational plants, under-construction and pipeline projects, the BESS section and the summary tables. For each item it lists what is assumed or not reported by ACME, and what was found wrong. Anything taken from the company’s Project Data file is treated as reported, so it is not listed. Capacity splits scaled pro-rata and commissioning delays are also left out. The Excel has not been changed; fixes are to be decided in the review.',
    { italics: true, color: '595959', para: { spacing: { after: 60 } } }),
  p('Key: UC = under construction; n.d. = not disclosed; Reg-30 = ACME stock-exchange filing; col T = capex at the type rate (Key Sheet C101–C105); col AI = capex from Project Data; Cr = Rs crore (Rs 10 mn).',
    { italics: true, color: '595959', para: { spacing: { after: 160 } } }),
];
for (const r of ROWS) {
  body.push(p(r.title, { size: 20, bold: true, para: { spacing: { before: 160, after: 60 }, keepNext: true } }));
  body.push(p('Assumed / not reported', { bold: true, para: { keepNext: true } }));
  r.assumed.forEach(t => body.push(bullet(t)));
  body.push(p('Wrong', { bold: true, para: { keepNext: true, spacing: { before: 60, after: 60 } } }));
  r.wrong.forEach(t => body.push(bullet(t)));
  if (r.ok) {
    body.push(p('Checked OK', { bold: true, para: { keepNext: true, spacing: { before: 60, after: 60 } } }));
    r.ok.forEach(t => body.push(bullet(t)));
  }
}

const doc = new Document({
  styles: { default: { document: { run: { font: F, size: 18 } } } },
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1080, bottom: 1080, left: 1080, right: 1080 } } }, children: body }],
});
Packer.toBuffer(doc).then(b => fs.writeFileSync(process.argv[2], b));
