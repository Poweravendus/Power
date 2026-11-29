"""Qualiance: detailed questions for management, each tied to a model input and its value impact.
Inputs: QUALIANCE_Model_v3.xlsx and notes/qfm_sensitivities.json (from qfm_sens.py).
Outputs: Qualiance_International_QFM_v1.docx (investor's report format) and notes/questions_for_management.md.
Run: python3 -I build_qfm.py"""
import json, sys
sys.path.insert(0, '/home/user/Power/research/_briefs')
from report_style import Report

BASE = '/home/user/Power/research/Qualiance_International'
S = json.load(open(f'{BASE}/notes/qfm_sensitivities.json'))
B = S['base']['tp']


def tp(k):
    return f"Rs.{S[k]['tp']:,.0f} ({S[k]['tp'] - B:+,.0f})"


def nd(k):
    return f"Rs.{S[k]['nd29'] / 10:,.1f} crore"


Q = []  # (section, lead, question, why, assume, worth)
def q(sec, lead, text, why, assume, worth):
    Q.append((sec, lead, text, why, assume, worth))

A = 'New factory: product, price and customers'
q(A, 'Product mix and price per piece',
  'Which garments will the new factory make (waterproof shells, softshells, padded jackets, track tops, tees, UPF knits), in what mix by pieces, and at what FOB price per piece for each?',
  'This is the single biggest number in the model. Capacity of 10.8 lakh pieces on 600 machines (about 1,800 a machine a year) looks sized for jackets. Listed peers earn Rs.640-830 a piece; management\'s Rs.180 crore peak implies about Rs.1,960.',
  'Rs.1,600 a piece in FY28E, +2.5% a year (Assumptions row 18).',
  f'Rs.1,300 a piece: {tp("newpx_1300")}. Rs.1,960: {tp("newpx_1960")}. Peer level Rs.800: {tp("newpx_800")}. Each Rs.100 a piece is worth about Rs.14 a share.')
q(A, 'Agilitas and Skechers trials',
  'Which products are in the Agilitas and Skechers trials, how many pieces, at what price, for India or export? What has to happen (audits, trial seasons, quality scores) before each places a full seasonal programme, and when?',
  'They are the only named customers for the new factory; there are no signed volumes yet.',
  'Fill of 30% / 50% / 80% with no named orders behind it (Assumptions row 16).',
  'Sets both price (Q1) and fill (Q7). A signed programme with volume and price is the one fact that would most firm up the target.')
q(A, 'Brand pipeline',
  'Which other brands are you talking to (names, categories), and what is a typical programme size in pieces a season? How many such programmes fill 8.6 lakh pieces (80%) by FY30?',
  'One brand programme may be 1-2 lakh pieces; filling 8.6 lakh pieces needs several brands, which also tells us the future customer concentration.',
  '8.6 lakh pieces from the new factory in FY30E.',
  'Fill, see Q7.')
q(A, 'Swiss and US work in the new factory',
  'How much of the new factory\'s output will be Swiss, SBB or US UPF work rather than brand work? Will any work move from the old plant?',
  'Technical work carries a higher price, which would support Rs.1,600 or more; but moving work out of the old plant would lower its use.',
  'The new factory is purely extra volume; the old plant stays at 85% use.',
  'Price, see Q1; old-plant use, see Q12.')
q(A, 'Who buys the fabric',
  'For brand orders, who buys the fabric: the brand (nominated fabric, often paid by the brand) or Qualiance? Is pricing cost-plus or a fixed FOB price set by the brand?',
  'If brands supply or nominate fabric, revenue per piece is lower but materials are a smaller share of sales; if Qualiance buys, it needs more working capital.',
  'New-factory materials 50% of its revenue (Assumptions row 31).',
  f'Materials 54%: {tp("mat_new_54")}. Materials 46%: {tp("mat_new_46")}.')

A = 'New factory: timing, ramp-up, capex and people'
q(A, 'Timeline',
  'What are the dates for building completion, machine delivery, trial runs, customer audits and first commercial shipment? What could still delay it?',
  'The start already slipped from March to July 2027, and the building changed from concrete (RCC) to a pre-engineered steel structure (PEB).',
  'Commercial output from July 2027: 9 months in FY28E (Assumptions row 15).',
  f'A start in October 2027 mostly hits FY28E earnings; the FY29E target barely moves ({tp("start_oct27")}). A delay into FY29 would cut the target directly.')
q(A, 'Fill rate',
  'What fill do you plan for FY28, FY29 and FY30, and what does each step depend on (orders, workers, audits)?',
  'Management said 30-35% / 60% / 90%. Our numbers are lower because no volumes are signed.',
  '30% / 50% / 80% of full-year capacity (Assumptions row 16).',
  f'Management\'s 35% / 60% / 90%: {tp("fill_mgmt_35_60_90")}. A slow 20% / 35% / 55%: {tp("fill_slow_20_35_55")}.')
q(A, 'Project cost',
  'Please reconcile the Rs.39.14 crore in the RHP (civil Rs.26.09 crore, machinery Rs.13.05 crore) with the Rs.40 crore and the Rs.25 crore + Rs.15 crore split mentioned in the meeting. How much is spent to date (Rs.2.4 crore by Sep-26), has PEB changed the cost, and is anything else needed (worker housing, effluent treatment, solar, warehouse)?',
  'Higher capex means more debt and depreciation, and the IPO money is already fully allotted.',
  'Rs.32 crore in FY27E and Rs.7.1 crore in FY28E; maintenance Rs.1.5-2.0 crore a year (Assumptions rows 58-59).',
  f'Rs.6 crore more capex: {tp("capex_plus60")}, and FY29E net debt rises to {nd("capex_plus60")} (base {nd("base")}).')
q(A, 'Hiring 1,000 workers',
  'Where will the 1,000 new workers come from, how long does training take, what is the wage against the existing plant, and how many pieces a machine do new tailors make in month 1 against month 12? Will you provide hostels?',
  'Tiruppur labour is tight, about 40% of workers are migrants, and attrition was 32.5% in FY26. New tailors are slower, so labour cost per piece is high in the first year.',
  'New-factory labour 24% of its revenue (Assumptions row 34).',
  f'27% of revenue: {tp("lab_new_27")}. 21%: {tp("lab_new_21")}.')
q(A, 'Fixed costs of the new factory',
  'What are the yearly fixed costs of the new factory: power, supervisors and managers, compliance audits, insurance, maintenance?',
  'Fixed costs decide how fast margins recover while the factory is partly empty.',
  'Rs.5 crore a year from July 2027 (Assumptions row 38).',
  f'Rs.7 crore a year: {tp("newfixed_70")}.')
q(A, 'Depreciation',
  'What useful lives will you use for the new building and machinery?',
  'Depreciation affects reported EPS from FY28.',
  'About 6.6% a year on the new assets, blended (Assumptions row 45).',
  'Small; it changes EPS by a few percent, not the cash.')

A = 'Existing plant and the Swiss business'
q(A, '1HFY27 volume and price',
  'How many pieces did the plant make in 1HFY27, at what average price per piece? How many sewing machines run today, and what is the plan for full-year FY27 pieces?',
  'Production is not disclosed. Our 1HFY27 estimate (about Rs.1,710 a piece) rests only on "about 80% use". The machine count (about 240) is from an analyst post, not the company.',
  '85% use (3.8 lakh pieces) and Rs.1,800 a piece in FY27E, +2.5% a year (Assumptions rows 7 and 9).',
  f'Price Rs.1,700: {tp("oldpx_1700")}; Rs.1,936 (FY26 level): {tp("oldpx_1936")}. Use 80%: {tp("util_80")}; 90%: {tp("util_90")}.')
q(A, 'Order book for 2HFY27 and FY28',
  'What is the value of confirmed Swiss and US orders for 2HFY27 and FY28? Did the Rs.6 crore of goods awaiting Swiss inspection at Sep-26 ship in October-November?',
  'Our FY27E of Rs.69 crore needs about Rs.38 crore in 2HFY27, the same as 2HFY26.',
  'FY27E revenue Rs.69.4 crore (Financials row 6).',
  'Tests FY27E directly; FY27E EPS ranges from Rs.4.9 to Rs.7.5 across the old-plant price cases.')
q(A, 'The Rs.13.8 crore customs order',
  'Was the Rs.13.8 crore Swiss customs order in FY26 a one-off? Does that buyer re-order on a cycle (for example every 3-5 years)?',
  'It is the main reason FY26 (Rs.1,936 a piece, 81% Swiss) looks like a peak.',
  'FY27E price Rs.1,800 assumes it does not repeat soon.',
  'Price, see Q12.')
q(A, 'Tender calendar',
  'Please list the current Swiss awards: buyer, product, value a year, start and expiry (some run to 2032, some re-tender around 2028), the number of approved suppliers on each, and your share in the last price rounds.',
  'A re-tender in 2028 falls inside our valuation year (FY29E) and covers part of about 60% of sales.',
  'Swiss business holds; no loss of awards.',
  'Losing one large award would cut the old-plant use; every 5 points of use is worth about Rs.13 a share.')
q(A, 'SBB tenders',
  'For the five SBB railway tenders (about Rs.10 crore) due in January-February 2027: which products, which plant, and what margin against existing work?',
  'They are the nearest visible new orders.',
  'Not in our numbers as extra revenue (the old plant is already at 85%).',
  'A win supports Rs.1,800+ a piece and 85-90% use (Q12).')
q(A, 'Contract pricing',
  'Are Swiss contracts priced in CHF or EUR? Is the price fixed for the life of the contract or reset each year, and do they include clauses for fabric, freight or currency changes?',
  'Cost-plus pricing is the basis for our +2.5% a year; a fixed price over several years would squeeze margins when costs rise.',
  'Old-plant price +2.5% a year; materials 46% (Assumptions rows 10 and 30).',
  f'Materials 49% (the 1HFY27 level): {tp("mat_old_49")}.')
q(A, 'Competition',
  'Who are the other approved Swiss suppliers (countries)? Have new suppliers entered since Switzerland removed duties on garments in 2024? Is the Swiss defence clothing budget rising?',
  'More suppliers would mean smaller orders per supplier or lower prices.',
  'Stable share (management: 25-30% of about Rs.200 crore).',
  'Price and use, see Q12.')

A = 'Other customers'
q(A, 'US buyer and tariffs',
  'What are the US UPF buyer\'s FY27 volumes and contract terms? With higher US duties on Indian garments, who pays the duty, has the buyer asked for price cuts, and is it moving orders to other countries?',
  'The US was 16.6% of FY26 sales and is the second-largest customer.',
  'US business is part of the old plant at 85% use; no tariff effect modelled.',
  'Use 80%: about Rs.13 a share lower (Q12).')
q(A, 'UK, India and others',
  'What are the plans for the UK (zero duty under the India-UK trade agreement) and the Indian market (Rs.0.9 crore in FY26)?',
  'They are the only other routes to lower the customer concentration (top 10 = 99.7%).',
  'Export share 92% in FY27E and 88% later (Assumptions row 27).',
  'Small for the target; important for risk.')

A = 'Costs and margins'
q(A, 'Material cost',
  'Why did material cost rise to 49% of sales in 1HFY27 from 43% in FY26: product mix, fabric prices, freight, or stock valuation? What do you expect for 2HFY27?',
  'Each point of material cost on the old plant is about 1 point of EBITDA margin.',
  'Old plant 46% of revenue (Assumptions row 30).',
  f'49%: {tp("mat_old_49")}. 44%: {tp("mat_old_44")}.')
q(A, 'Wages and headcount',
  'What is the headcount today (283 at FY26), the wage increase for FY27, and why was 1HFY27 employee cost only Rs.6.1 crore against Rs.8.8 crore in 1HFY26?',
  'Rs.420 a piece implies about Rs.10 crore of employee cost in 2HFY27, against Rs.6.1 crore in 1HFY27. Either 1H was unusually low or our 2H is too high.',
  'Old-plant labour Rs.420 a piece in FY27E, +4% a year (Assumptions rows 32-33).',
  f'Rs.460 a piece: {tp("lab_old_460")}.')
q(A, 'Overheads',
  'What are the main other expenses (job work, testing, freight, compliance audits, power), and which of them are fixed?',
  'Overheads were 12% of sales in FY26.',
  'Rs.7 crore fixed (+5% a year) plus 3% of sales (Assumptions rows 35-37).',
  'About Rs.11 a share for each Rs.1 crore a year.')
q(A, 'Margin guidance',
  'You expect the combined margin to stay at the FY26 level (21.9%). How, when 1HFY27 was 17.0% and brand work usually earns less than Swiss work?',
  'Our margin is 17-18%; management\'s view is 4 points higher.',
  'EBITDA margin 17.8% / 16.6% / 17.0% / 18.4% in FY27E-FY30E.',
  'Each point of margin in FY29E is worth about Rs.18 a share at 20x.')

A = 'Currency, other income and tax'
q(A, 'Currency gains and hedging',
  'In which currencies do you invoice, do you hedge, and how much of the Rs.3.2 crore FY26 currency gain was realised against year-end restatement?',
  'Currency gains were about 27% of FY26 profit and 4.3% of exports.',
  'Currency gain 1% of exports (Assumptions row 41).',
  f'0%: {tp("fx_0")}. 2.5%: {tp("fx_25")}.')
q(A, 'Export incentives',
  'What drawback and RoSCTL rates do you receive now, and are they secure for brand exports?',
  'Small but pure margin.',
  '0.8% of garment sales (Assumptions row 25).',
  'About Rs.9 a share for each 0.5 point.')
q(A, 'IPO cash',
  'Where is the unspent IPO money kept, what does it earn, and how much will be left at March 2027?',
  'Interest income falls as the money is spent on the factory.',
  '6.5% yield; most cash spent by about March 2027 (Assumptions rows 42-43).',
  'Mainly FY27E other income.')
q(A, 'Tax',
  'Is the company on the 25.17% tax rate (section 115BAA) for all years, and are there any deferred tax items?',
  'FY26 tax rate in the audited half-years swung from 8% to 38%.',
  '25.17% (Assumptions row 48).',
  'Small.')

A = 'Working capital and funding'
q(A, 'Inventory',
  'How will inventory fall from 111 days at Sep-26 to your 81-85 day target by March 2027? How much is raw material, work in progress, and finished goods waiting for inspection?',
  'Inventory has absorbed most of the profit: FY23-FY26 profit Rs.21 crore against free cash flow of Rs.3 crore.',
  '110 / 100 / 90 / 85 days of revenue in FY27E-FY30E (Assumptions row 51).',
  f'Stuck at 110 days: target {tp("inv_flat_110")}, but FY29E net debt rises to {nd("inv_flat_110")} (base {nd("base")}).')
q(A, 'Receivables',
  'What are the payment terms by customer (Swiss government, US buyer, brands), and what does ECGC cover and bill discounting cost?',
  'Receivables were 76 days at FY26 and about 66 days at Sep-26.',
  '65 / 60 / 55 / 55 days (Assumptions row 52).',
  f'70 days throughout: FY29E net debt {nd("rec_flat_70")}.')
q(A, 'Funding the ramp-up',
  'What bank limits are sanctioned for packing credit (Rs.12.8 crore used at Sep-26), will they rise for the new factory, and what is the repayment schedule of the term loans?',
  'Our model needs a small extra loan in FY28E as working capital grows.',
  'Packing credit flat at Rs.12.8 crore; term loans fall Rs.1 crore a year; minimum cash Rs.3 crore (Assumptions rows 63-65).',
  'Interest cost; small for the target.')
q(A, 'Dividends and capital use',
  'What is the dividend policy, and is any further expansion or acquisition planned before FY30?',
  'Decides whether cash builds up or goes into new capacity.',
  'No dividend; no capex beyond the new factory (Assumptions rows 58-59 and 66).',
  'Balance sheet only.')

A = 'Governance and accounts'
q(A, 'Loan to the promoter',
  'Why did the company lend Rs.3.76 crore to Vipul Badani (Mar-26) while it owed banks Rs.28.5 crore? Has the board adopted a policy that prevents loans to promoters?',
  'RHP p.182 and p.189; repaid at the IPO.',
  'No repeat.',
  'A governance discount; not in the numbers.')
q(A, 'Family pay',
  'What is the basis for family pay of Rs.2.31 crore in FY26 (Rs.0.84 crore in FY25) plus Rs.1.31 crore of reimbursements, and what will it be in FY27?',
  'About 22% of FY26 pre-tax profit (RHP p.189-190).',
  'Inside other expenses and employee cost.',
  'Each Rs.1 crore a year is worth about Rs.11 a share at 20x.')
q(A, 'Promoter share sale',
  'Why did promoters sell 13.37 lakh shares at Rs.127 in August 2026 (RHP p.63, 65-66, 83), when RHP p.67 says no promoter-group shares changed hands in the six months before filing? Are more sales planned after the lock-in?',
  'Insider selling just before listing is a signal we need explained.',
  'Not modelled.',
  'Governance.')
q(A, 'Silvertraq',
  'What were the Rs.2.25 crore sales to group company Silvertraq International in each of FY24 and FY25, on what terms, and why were they described in the meeting as no related-party activity? Any dealings in FY27?',
  'RHP related-party note; management said the family D2C brand has no dealings with the company.',
  'Not modelled.',
  'Governance.')
q(A, 'Resignations after listing',
  'Why did director Krupa Badani and the company secretary resign about 10 days after listing, and who replaced them?',
  'The resignations came during six lower circuits.',
  'Not modelled.',
  'Governance.')
q(A, 'Restated against audited profit',
  'What explains restated FY26 PAT of Rs.11.9 crore against audited Rs.10.7 crore, and the Rs.1.48 crore prior-period item in 1HFY26?',
  'Earnings history is the base of our forecast.',
  'We use restated figures.',
  'History only.')
q(A, 'Auditor and revaluation',
  'Why was the auditor changed? When were land and building revalued (reserve Rs.9.9 crore), by whom, and which assets?',
  'Revaluation lifts book value and depreciation.',
  'Rs.0.65 crore a year of depreciation on revalued assets (Assumptions row 46).',
  'Book value (P/BV cross-check) and EPS slightly.')
q(A, 'IPO costs',
  'Please give a breakdown of the Rs.5.9 crore of IPO costs (13% of the money raised).',
  'High for an issue of this size.',
  'Charged to securities premium (Assumptions row 61).',
  'None on earnings.')

A = 'Disclosure'
q(A, 'More disclosure',
  'Will you disclose each half-year: pieces made, price per piece, capacity use for each plant, order book, and sales by customer group? When might you move to the main board?',
  'These are the numbers we have to estimate today; with them we can update the model every half-year.',
  '-',
  'Lower uncertainty on every line above.')

# ---------------- ranking table ----------------
RANK = [('New-factory price per piece', 'Rs.1,600', 'Rs.800 (peer level)', 'newpx_800'),
        ('New-factory fill', '30 / 50 / 80%', '20 / 35 / 55%', 'fill_slow_20_35_55'),
        ('New-factory price per piece', 'Rs.1,600', 'Rs.1,300', 'newpx_1300'),
        ('New-factory materials', '50% of sales', '54%', 'mat_new_54'),
        ('New-factory labour', '24% of sales', '27%', 'lab_new_27'),
        ('Old-plant materials', '46% of sales', '49% (1HFY27)', 'mat_old_49'),
        ('Old-plant price, FY27E', 'Rs.1,800', 'Rs.1,700', 'oldpx_1700'),
        ('New-factory fixed costs', 'Rs.5 crore a year', 'Rs.7 crore', 'newfixed_70'),
        ('Old-plant labour, FY27E', 'Rs.420 a piece', 'Rs.460', 'lab_old_460'),
        ('Currency gain', '1% of exports', '0%', 'fx_0'),
        ('Old-plant use', '85%', '80%', 'util_80'),
        ('Project capex', 'Rs.39 crore', 'Rs.45 crore', 'capex_plus60'),
        ('Inventory days', '110 to 85', 'Stays at 110', 'inv_flat_110'),
        ('Upside: management fill', '30 / 50 / 80%', '35 / 60 / 90%', 'fill_mgmt_35_60_90'),
        ('Upside: management price', 'Rs.1,600', 'Rs.1,960', 'newpx_1960')]

r = Report()
r.title('Qualiance International Ltd: Questions for Management')
r.bullet('Purpose:', 'questions for the next meeting, in order of how much the answer moves our numbers. The goal is to replace our estimates with the company\'s own facts.')
r.bullet('How to read each question:', '"Why we ask" is what we see today; "We assume" is the current model input (QUALIANCE_Model_v3.xlsx, Assumptions sheet row); "What it is worth" is the target price if the answer differs, changing one input at a time.')
r.bullet('Base:', f'target Rs.{B:,.0f} (20x FY29E EPS of Rs.{S["base"]["eps29"]:.1f}). Each 1x of P/E is worth Rs.{S["base"]["eps29"]:.0f} a share.')

r.heading('Which Answers Matter Most')
rows = [['Input', 'We assume', 'If the answer is', 'FY29E EPS (Rs.)', 'Target (Rs.)', 'Change (Rs.)']]
rows.append(['Base case', '-', '-', f'{S["base"]["eps29"]:.1f}', f'{B:,.0f}', '-'])
for name, a, alt, k in RANK:
    rows.append([name, a, alt, f'{S[k]["eps29"]:.1f}', f'{S[k]["tp"]:,.0f}', f'{S[k]["tp"] - B:+,.0f}'])
r.table(rows, [4.4, 2.8, 3.0, 2.3, 2.1, 2.1], bold_rows=(1,), left_cols=(0, 1, 2))
r.note('Source: QUALIANCE_Model_v3.xlsx, one input changed at a time and recalculated (scripts/qfm_sens.py, notes/qfm_sensitivities.json). All checks stayed at zero.')
r.bullet('Reading the table:', 'the new factory (price, fill and its costs) is worth more than everything else put together. Price per piece alone ranges from Rs.149 to Rs.314. Working-capital answers barely move the target but decide how much debt the company carries.')

sec = None
for i, (s, lead, text, why, assume, worth) in enumerate(Q, 1):
    if s != sec:
        r.heading(s); sec = s
    r.bullet(f'Q{i}. {lead}:', text, keep=True, after=1)
    r.labelled([('Why we ask: ', True), (why, False)], keep=True)
    r.labelled([('We assume: ', True), (assume, False)], keep=True)
    r.labelled([('What it is worth: ', True), (worth, False)], after=5)

r.heading('Documents and Data to Request')
for lead, t in [('Production:', 'pieces made and machines in use, by month or half-year, FY24 to date.'),
                ('Sales:', 'by customer (top 10), by country and by product type, FY24 to 1HFY27.'),
                ('Order book:', 'confirmed orders by customer and delivery month for 2HFY27 and FY28.'),
                ('Swiss tenders:', 'list of awards with value, start and expiry dates, and number of approved suppliers.'),
                ('New factory:', 'project schedule, spend to date, machinery orders, and the business plan behind the Rs.180 crore peak.'),
                ('Costing:', 'a cost sheet for a typical Swiss jacket and a typical brand garment (fabric, trims, labour minutes, overheads, margin).'),
                ('Working capital:', 'inventory split (raw material, work in progress, finished goods) at Sep-26 and bank limits sanctioned.'),
                ('Governance:', 'board policy on related-party transactions and loans, and FY27 family pay.')]:
    r.bullet(lead, t)
r.note('After the meeting, change the listed Assumptions rows in the model and record the answers in notes/assumptions_agreed.md.')
r.save(f'{BASE}/Qualiance_International_QFM_v1.docx')

# ---------------- markdown copy (running list) ----------------
md = ['# Qualiance: questions for management (detailed, 29-Nov-2026)', '',
      f'Ranked by impact on the target (base Rs.{B:,.0f}, 20x FY29E EPS Rs.{S["base"]["eps29"]:.1f}). Sensitivities: notes/qfm_sensitivities.json. Word version: Qualiance_International_QFM_v1.docx.', '']
sec = None
for i, (s, lead, text, why, assume, worth) in enumerate(Q, 1):
    if s != sec:
        md += [f'## {s}', '']; sec = s
    md += [f'**Q{i}. {lead}.** {text}', f'- Why we ask: {why}', f'- We assume: {assume}', f'- What it is worth: {worth}', '']
open(f'{BASE}/notes/questions_for_management.md', 'w').write('\n'.join(md))
print('questions', len(Q))
