"""Detailed BS / CFS line mapping (as the New Energy template) for FY24–FY26 (hist.json) and H1 FY27 (Q2 FY27 results p.8–9)."""
import json, sys
d = json.load(open('hist.json'))
hm = json.load(open(sys.argv[1]))
B, C, N = d['bs']['lines'], d['cfs']['lines'], d['bs']['note_detail']
Y = ['FY24', 'FY25', 'FY26']
v = lambda sec, k, y: (sec.get(k, {}) or {}).get(y) or 0.0
H = hm['hist']


def put(key, fn):
    H[key] = {y: round(fn(y), 2) for y in Y}


# ---- balance sheet ----
put('unitcap', lambda y: v(B, 'unit_capital', y))
put('oeq', lambda y: v(B, 'other_equity', y))
put('roc', lambda y: v(B, 'distribution_repayment_of_capital', y))
put('nci', lambda y: v(B, 'non_controlling_interests', y))
put('debt_lt', lambda y: v(B, 'borrowings_non_current', y))
put('debt_st', lambda y: v(B, 'borrowings_current', y))
put('debt', lambda y: v(B, 'borrowings_non_current', y) + v(B, 'borrowings_current', y))
put('nhai', lambda y: v(B, 'other_financial_liabilities_non_current', y))
put('prov_nc', lambda y: v(B, 'provisions_non_current', y))
put('dtl', lambda y: v(B, 'deferred_tax_liabilities_net', y))
put('oncl_oth', lambda y: v(B, 'other_non_current_liabilities', y))
put('intang', lambda y: v(B, 'other_intangible_assets', y))
put('ppe', lambda y: v(B, 'property_plant_and_equipment', y))
put('cwip', lambda y: v(B, 'capital_work_in_progress', y))
put('goodwill', lambda y: v(B, 'goodwill', y))
put('hamfa', lambda y: v(N, 'SCA_receivable_HAM_annuity_non_current_in_other_NC_fin_assets', y) + v(N, 'SCA_receivable_HAM_annuity_current_in_other_current_fin_assets', y))
put('onfa', lambda y: v(B, 'other_non_current_financial_assets', y) - v(N, 'SCA_receivable_HAM_annuity_non_current_in_other_NC_fin_assets', y))
put('dta', lambda y: v(B, 'deferred_tax_assets_net', y))
put('ntax', lambda y: v(B, 'non_current_tax_assets_net', y))
put('onca', lambda y: v(B, 'other_non_current_assets', y))
put('inv', lambda y: v(B, 'inventories', y))
put('recv', lambda y: v(B, 'trade_receivables', y))
put('cash_ce', lambda y: v(B, 'cash_and_cash_equivalents', y))
put('bank', lambda y: v(B, 'bank_balances_other_than_cash', y))
put('cinv', lambda y: v(B, 'current_investments', y))
put('ocfa', lambda y: v(B, 'other_current_financial_assets', y) - v(N, 'SCA_receivable_HAM_annuity_current_in_other_current_fin_assets', y))
put('oca', lambda y: v(B, 'other_current_assets', y))
put('pay', lambda y: v(B, 'trade_payables_msme', y) + v(B, 'trade_payables_others', y))
put('ocfl', lambda y: v(B, 'other_financial_liabilities_current', y))
put('ocl', lambda y: v(B, 'other_current_liabilities', y))
put('prov_c', lambda y: v(B, 'provisions_current', y))
put('ctl', lambda y: v(B, 'current_tax_liabilities_net', y))
# ---- cash flow ----
fin24 = ['finance_cost_interest_on_term_loan_ncd_and_others', 'finance_cost_unwinding_NHAI_deferred_payment', 'finance_cost_unwinding_provisions_and_fin_liabilities',
         'finance_cost_unwinding_major_maintenance_provision', 'finance_cost_finance_and_bank_charges', 'finance_cost_modification_loss_on_financial_liability']
put('cf_pbt', lambda y: v(C, 'profit_before_tax_starting_point', y))
put('cf_da', lambda y: v(C, 'depreciation_on_ppe', y) + v(C, 'amortisation_of_intangible_assets', y))
put('cf_exc', lambda y: v(C, 'impairment_of_intangible_assets', y) + v(C, 'impairment_of_goodwill', y) + v(C, 'impairment_of_financial_assets', y))
put('cf_fin', lambda y: v(C, 'finance_cost', y) + sum(v(C, k, y) for k in fin24))
put('cf_oi', lambda y: v(C, 'interest_income_from_bank_deposits', y))
put('cf_mod', lambda y: v(C, 'gain_loss_on_modification_of_annuity', y))
put('cf_invg', lambda y: v(C, 'gain_on_sale_of_investments_net', y) + v(C, 'loss_gain_on_investments_at_fvtpl_net', y))
named = ['cf_pbt', 'cf_da', 'cf_exc', 'cf_fin', 'cf_oi', 'cf_mod', 'cf_invg']
put('cf_othnc', lambda y: v(C, 'operating_profit_before_working_capital_changes', y) - sum(H[k][y] for k in named))
put('cf_recv', lambda y: v(C, 'wc_trade_receivables', y))
put('cf_ham', lambda y: v(C, 'wc_other_financial_assets', y))
put('cf_inv', lambda y: v(C, 'wc_inventories', y))
put('cf_oassets', lambda y: v(C, 'wc_other_assets', y))
put('cf_pay', lambda y: v(C, 'wc_trade_payables', y))
put('cf_prov', lambda y: v(C, 'wc_provisions', y))
put('cf_ofl', lambda y: v(C, 'wc_other_financial_liabilities', y))
put('cf_ol', lambda y: v(C, 'wc_other_liabilities', y))
put('cf_tax', lambda y: v(C, 'income_tax_paid_net_of_refund', y))
put('cf_acq', lambda y: v(C, 'acquisition_of_subsidiaries_business_combination', y))
put('cf_capex', lambda y: v(C, 'acquisition_of_ppe_cwip_and_intangibles', y))
put('cf_disp', lambda y: v(C, 'proceeds_from_disposal_of_ppe', y))
put('cf_bank', lambda y: v(C, 'bank_deposits_net_incl_interest', y))
put('cf_cinv', lambda y: v(C, 'current_investments_net', y))
put('cf_int', lambda y: 0.0)
put('cf_units', lambda y: v(C, 'proceeds_from_issue_of_units', y) + v(C, 'unit_issue_expenses', y))
put('cf_pref', lambda y: v(C, 'proceeds_from_issue_of_preference_shares', y) + v(C, 'redemption_of_preference_shares', y))
put('cf_borr', lambda y: v(C, 'proceeds_from_borrowings', y))
put('cf_repay', lambda y: v(C, 'repayment_of_borrowings', y))
put('cf_procfee', lambda y: v(C, 'processing_fees_paid', y))
put('cf_finpaid', lambda y: v(C, 'finance_costs_paid_interest_paid', y))
put('cf_dist', lambda y: v(C, 'distributions_paid_to_unitholders', y))
put('cf_ncidist', lambda y: v(C, 'dividend_paid_to_non_controlling_interests', y))
put('cf_acqcash', lambda y: v(C, 'cash_added_on_acquisition_of_subsidiaries', y))
put('cf_open', lambda y: v(C, 'opening_cash_and_cash_equivalents', y))

# ---- H1 FY27 (30-Sep-26 BS, H1 CFS) ----
h = hm['h1']
nc_oth, c_oth = 47676.55 - 47007.11, 17062.23 - 16768.14
h.update(unitcap=128610.63, oeq=-50600.94, roc=-18257.95, nci=3535.23, debt_lt=97868.71, debt_st=28595.40, debt=126464.11,
         nhai=1813.60, prov_nc=2806.41, dtl=6343.77, oncl_oth=26.93, intang=108249.45, ppe=751.06, cwip=0.0, goodwill=0.0,
         hamfa=round(45072.12 - nc_oth + 17233.13 - c_oth, 2), onfa=round(nc_oth, 2), dta=1014.70, ntax=1419.24, onca=795.96,
         inv=137.59, recv=1134.14, cash_ce=21376.72, bank=6957.70, cinv=1116.49, ocfa=round(c_oth, 2), oca=1977.02,
         pay=round(75.38 + 1358.56, 2), ocfl=1799.18, ocl=410.57, prov_c=2835.11, ctl=14.73,
         cf_pbt=8193.14, cf_da=round(85.71 + 5426.63, 2), cf_exc=145.22, cf_fin=4587.52, cf_oi=-394.43, cf_mod=-1063.05,
         cf_invg=round(-113.03 + 2.99, 2), cf_recv=-247.49, cf_ham=2839.39, cf_inv=-23.46, cf_oassets=761.80, cf_pay=-240.14,
         cf_prov=79.44, cf_ofl=-23.51, cf_ol=-114.13, cf_tax=-1386.89, cf_acq=-17.41, cf_capex=-51.71, cf_disp=0.61, cf_bank=-1085.30,
         cf_cinv=856.83, cf_int=0.0, cf_units=0.0, cf_pref=0.0, cf_borr=35642.00, cf_repay=-24915.36, cf_procfee=-111.29,
         cf_finpaid=-4201.01, cf_dist=-10387.03, cf_ncidist=-515.17, cf_acqcash=0.0, cf_open=7670.48)
h['cf_othnc'] = round(16846.07 - sum(h[k] for k in ['cf_pbt', 'cf_da', 'cf_exc', 'cf_fin', 'cf_oi', 'cf_mod', 'cf_invg']), 2)
# old aggregate keys no longer used
for k in ('oncl', 'mmr_prov', 'otnca', 'otca', 'otcl', 'cf_other', 'cf_wcoth', 'cf_invoth', 'cf_finoth'):
    H.pop(k, None); h.pop(k, None)

# ---- checks ----
EQ = ['unitcap', 'oeq', 'roc', 'nci', 'debt', 'nhai', 'prov_nc', 'dtl', 'oncl_oth']
AS_ = ['intang', 'ppe', 'cwip', 'goodwill', 'hamfa', 'onfa', 'dta', 'ntax', 'onca', 'inv', 'recv', 'cash_ce', 'bank', 'cinv', 'ocfa', 'oca']
CL = ['pay', 'ocfl', 'ocl', 'prov_c', 'ctl']
OPS = ['cf_pbt', 'cf_da', 'cf_exc', 'cf_fin', 'cf_oi', 'cf_mod', 'cf_invg', 'cf_othnc', 'cf_recv', 'cf_ham', 'cf_inv', 'cf_oassets', 'cf_pay', 'cf_prov', 'cf_ofl', 'cf_ol', 'cf_tax']
INV = ['cf_acq', 'cf_capex', 'cf_disp', 'cf_bank', 'cf_cinv', 'cf_int']
FIN = ['cf_units', 'cf_pref', 'cf_borr', 'cf_repay', 'cf_procfee', 'cf_finpaid', 'cf_dist', 'cf_ncidist']
for y, src in [(y, {k: H[k][y] for k in H if isinstance(H[k], dict) and y in H[k]}) for y in Y] + [('H1', h)]:
    bs = sum(src[k] for k in EQ) - sum(src[k] for k in AS_) + sum(src[k] for k in CL)
    cfo, cfi, cff = (sum(src[k] for k in g) for g in (OPS, INV, FIN))
    close = src['cf_open'] + cfo + cfi + cff + src['cf_acqcash']
    rep = {'FY24': (12473.14, -36320.16, 23636.88), 'FY25': (12374.41, -54252.87, 44707.31), 'FY26': (33015.06, -3615.16, -27072.14),
           'H1': (18491.08, -296.98, -4487.86)}[y]
    print(y, 'BS diff', round(bs, 2), '| CFO', round(cfo, 2), rep[0], '| CFI', round(cfi, 2), rep[1], '| CFF', round(cff, 2), rep[2],
          '| close', round(close, 2), 'BS cash&CE', src['cash_ce'])
json.dump(hm, open(sys.argv[2], 'w'), indent=1)
