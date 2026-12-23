"""Ratnaveer: update note after two 20% lower circuits (22-23 Dec 2026). Run: python3 -I build_update_2026_12_23.py"""
import sys, openpyxl
sys.path.insert(0, '/home/user/Power/research/_briefs')
from report_style import Report
BASE = '/home/user/Power/research/Ratnaveer_Precision'
OUT = f'{BASE}/Ratnaveer_Update_2026-12-23.docx'
so = openpyxl.load_workbook(f'{BASE}/RATNAVEER_Model_v2.xlsx', data_only=True)['SOTP']
P = 330.60
SH = so['C19'].value; ND = so['C17'].value; SSEV = so['C7'].value; CCL_E = so['C10'].value
ss_ps = (SSEV - ND) / SH; sotp = so['C20'].value
ccl_paid = P - ss_ps
grid = {(m, d): (SSEV + CCL_E * m * (1 - d) - ND) / SH for m in (10, 15, 20) for d in (0, 0.25, 0.5)}
r = Report()
r.title('Ratnaveer Precision Engineering Ltd: Update after two lower circuits')
r.note('23-Dec-2026. Price Rs.330.60 (BSE, 20% lower circuit, 23-Dec intraday; Business Standard). Rs. crore unless stated. For internal discussion; not investment advice.')

r.heading('What Happened')
r.bullet('Two 20% lower circuits:', 'Rs.514.55 (21-Dec) to Rs.411.65 (22-Dec) to Rs.330.60 (23-Dec): -36% in two days, after a four-fold rise in 2026 (Rs.129 low on 30-Mar-2026).')
r.bullet('Not alone:', 'on 22-Dec Ratnaveer, AGI Infra, Hubtown, Marsons, Motisons Jewellers and Shalimar Paints all hit 20% lower circuits; five of them fell at the same time, between 11:30 and 12:00 (CNBC-TV18, 22 and 23-Dec). Hubtown, AGI Infra, Motisons, Commercial Syn Bags, Manaksia Coated Metals and Sunshine Pictures were locked again on 23-Dec (Business Standard, 23-Dec).')
r.bullet('The trigger was elsewhere:', 'the Enforcement Directorate searched nine locations in Punjab, including the office and home of AGI Infra\'s founder Sukhdev Singh, in a foreign-exchange (FEMA) probe (Moneycontrol, Zee Business, 22-Dec). Social-media posts linked other companies to raids; Marsons and Shalimar Paints denied them as "false and baseless" (CNBC-TV18; Business Standard).')
r.bullet('Nothing from Ratnaveer:', 'no filing or statement explains the fall; its only filing was the closure of a dormant UAE subsidiary (21-Dec). No insider selling, no pledge (StockScans).')

r.heading('The Common Link: the Same Traders Own These Stocks')
r.para('We could not read the media reports in full. Shareholding filings and bulk deals (StockScans) show the same active traders holding and trading Ratnaveer and the other stocks that fell:')
r.table([['Holder', 'Ratnaveer (Sep-26)', 'Also in', 'What they do'],
         ['Chungath Karunakaran Padma Kumar', '2.68%', 'AGI Infra 4.16%, Acetech 9.8%', 'Sold Rs.73 crore of Ratnaveer in Oct-2026'],
         ['Thakkar Nileshkumar Farshuram HUF', '3.17% (new)', 'AGI Infra (traded Rs.150+ crore), Nazara, Shringar', 'Buys and sells Ratnaveer almost weekly'],
         ['Arthkumbh Ventures LLP', '2.57% (new)', 'AGI Infra (repeated trades), Asian Granito', 'Bought Rs.70 crore of Ratnaveer Sep-Nov'],
         ['Astorne Capital VCC - Arven (offshore)', '1.47% (Jun-26; below 1% by Sep)', 'AGI Infra, Hubtown, 20+ small caps', 'Bought 10 lakh at Rs.171 (Apr-26)'],
         ['Trade Delta LLP', '1.20%', 'Commercial Syn Bags (also hit 23-Dec)', 'Bought at Rs.181, sold at Rs.331'],
         ['Saint Capital Fund (offshore)', '1.14%', 'Highness Microelectronics, 20+ SME stocks', 'Small-cap holder'],
         ['Others: Unitbhai Mehta 2.14%, Jainam Broking 1.49%, Gitaben Shah 1.25%', '4.9%', 'TFCI, Shyam Metalics, Cupid', 'New holders in Sep-26']],
        [4.6, 2.6, 4.6, 4.4], left_cols=(0, 1, 2, 3), size=8)
r.note('Source: StockScans shareholding (public holders named at 1% or more) and bulk/block deals, Dec-2025 to Dec-2026. Holding at Sep-2026; current holdings unknown.')
r.bullet('About 15% of the company is with these traders:', 'about a quarter of the non-promoter shares. Institutions hold almost nothing (FII 3.3%, DII nil).')
r.bullet('What it means:', 'when the AGI Infra raid hit, the same network had to sell (margin calls, loss of borrowing, fear of a wider probe) across every stock it owned at once. With no institutional buyers underneath, the stocks went straight to the circuit limit.')
r.bullet('And what it says about the rally:', 'the four-fold rise came on heavy trading by these desks and holders (630 bulk and block deals in 13 months), in jumps on CCL press releases, with flat thin days in between. The 2026 price was set by a few traders, not by long-term owners. Inference from the data; not confirmed.')
r.bullet('Our own coverage is touched:', 'Saint Capital Fund also holds 1.6% of Highness Microelectronics (Sep-26).')

r.heading('Has the Business Changed?')
r.bullet('Nothing new in the business:', 'no new filing, results or order change. CCL trial runs were due 20-Dec to 20-Jan (Q2FY27 call p.9), first production Feb-2027.')
r.bullet('The old red flags matter more now (from our first note):')
for lead, t in [('Profit quality:', 'raw material capitalised as R&D, Rs.56.8 crore in FY26 = 75% of PBT (AR26 note 61 p.207).'),
                ('Cash:', 'operating cash flow negative in FY26 and H1FY27; receivables +166%; supplier advances Rs.170 crore (AR26 notes 10, 14).'),
                ('Equity:', 'about Rs.800 crore raised in three years; promoter took warrants at Rs.143-159 and skipped the rights issue at Rs.264 (LOF p.20).'),
                ('Credibility:', 'CCL guidance went from Rs.750 crore to Rs.2,005 crore within five days; claimed orders for 50% of capacity have no named customers (PR 21 and 26-Nov-2026).'),
                ('Controls:', 'audit trail not enabled in Tally (AR26 note 59 p.206); rights money mixed into cash-credit accounts (monitoring agency p.6-7).')]:
    r.labelled([(lead + ' ', True), (t, False)])
r.bullet('New risk:', 'if regulators look at trading in this group of stocks, Ratnaveer could face questions even though it is not named today.')

r.heading('Valuation at Rs.330')
r.table([['Rs. per share', 'Value', 'vs Rs.330.60'],
         ['Stainless steel alone (16x FY29E EV/EBITDA, all net debt)', f'{ss_ps:,.0f}', f'{ss_ps/P-1:+.0%}'],
         ['Sum of the parts (CCL 15x, 25% discount)', f'{sotp:,.0f}', f'{sotp/P-1:+.0%}'],
         ['SOTP with CCL at 10x and a 50% discount', f'{grid[(10, 0.5)]:,.0f}', f'{grid[(10, 0.5)]/P-1:+.0%}'],
         ['SOTP with CCL at 20x and no discount', f'{grid[(20, 0)]:,.0f}', f'{grid[(20, 0)]/P-1:+.0%}'],
         ['What the price pays for CCL', f'{ccl_paid:,.0f}', '-']],
        [8.6, 2.6, 2.6], bold_rows=(2,))
r.note('Source: RATNAVEER_Model_v2.xlsx (SOTP sheet), 87.7 mn diluted shares, FY29E.')
r.bullet('The market now gives CCL almost nothing:', f'the price roughly equals our value of the stainless business alone (Rs.{ss_ps:,.0f}).')
r.bullet('On paper it is cheap; in practice the price is not yet a real price:', 'a stock locked at the lower circuit has sellers and no buyers. Until it trades freely, nobody knows where buyers are.')

r.heading('What We Would Do')
r.bullet('Do not buy into the lower circuits.', 'Positions held by a few traders can keep unwinding for days.', tick=True)
r.bullet('Wait for four things:', '(1) the stock trades freely for several sessions on normal volume; (2) the 22-23 Dec bulk and block deals show who sold; (3) any exchange query and company reply; (4) news on the CCL trial run (due by 20-Jan-2027).', tick=True)
r.bullet('Then size it as an option, not a core holding:', 'the business case (stainless at about today\'s price, CCL as the upside) is intact on our numbers, but the shareholder base and accounting flags argue for a small position with a hard limit.', tick=True)
r.bullet('Rating:', f'by the rule the SOTP gives {sotp/P-1:+.0%}, a BUY; we put it Under Review until the four checks above are met. The investor decides.', tick=True)
r.sub('Questions for the company now')
for q in ['Does the company or the promoter know the large public holders (Thakkar HUF, Arthkumbh, Padma Kumar, Unitbhai Mehta), and were any of them QIP or rights allottees?',
          'Has the company received any query from the exchanges, SEBI or other agencies?',
          'Status of the CCL trial run that was due to start on 20-Dec: has the first line produced saleable sheets?',
          'Will the promoter buy shares at these prices to show confidence?']:
    r.bullet('', q)
r.save(OUT)
print('saved', OUT, round(ss_ps), round(sotp), round(ccl_paid))
