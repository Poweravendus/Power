"""Map the extracted Vertis consolidated history (hist.json, Rs mn) onto the model's Consolidated rows."""
import json, sys

d = json.load(open(sys.argv[1]))
P, B, C, O, N = d['pnl']['lines'], d['bs']['lines'], d['cfs']['lines'], d['other'], d['bs']['note_detail']
YRS = ['FY24', 'FY25', 'FY26']


def v(sec, k, y):
    x = sec.get(k, {}).get(y)
    return 0.0 if x is None else x


def s(sec, keys, y, signs=None):
    return round(sum((signs[i] if signs else 1) * v(sec, k, y) for i, k in enumerate(keys)), 2)


hist = {}


def put(key, fn):
    hist[key] = {y: fn(y) for y in YRS}


# P&L
opex_keys = ['employee_benefits_expense', 'operation_and_maintenance_expenses', 'operating_expenses', 'independent_consultancy_and_project_monitoring_fees',
             'insurance_expenses', 'project_management_fees', 'corporate_social_responsibility', 'legal_and_professional', 'other_expenses',
             'audit_fees_auditor_of_subsidiaries']
trust_keys = ['valuation_expenses', 'audit_fees_statutory_auditor_of_trust', 'trustee_fees', 'rating_fees']
put('rev', lambda y: v(P, 'revenue_from_operations', y))
put('opex', lambda y: s(P, opex_keys, y))
put('mmr', lambda y: v(P, 'provision_for_major_maintenance_obligation', y))
put('prem', lambda y: 0.0)
put('imfee', lambda y: s(P, ['investment_manager_fees', 'management_support_services_fees'], y))
put('trustexp', lambda y: s(P, trust_keys, y))
put('oi', lambda y: s(P, ['interest_income_from_bank_deposits', 'profit_on_sale_of_assets_investments', 'other_income'], y))
put('da', lambda y: round(v(P, 'depreciation_on_ppe', y) + v(P, 'amortisation_of_intangible_assets', y) - v(P, 'exceptional_items', y), 2))
put('fin', lambda y: s(P, ['finance_costs_interest_on_term_loan_ncd_and_others', 'finance_costs_other'], y))
put('ctax', lambda y: v(P, 'current_tax', y))
put('dtax', lambda y: v(P, 'deferred_tax', y) + v(P, 'tax_earlier_years', y))
put('nci_pat', lambda y: v(P, 'pat_attributable_to_non_controlling_interests', y))
hist['dpu'] = {y: O['dpu_declared_rs'][y] for y in YRS}
# NDCF: DRHP key-metrics figures (FY26 per DRHP 18,991.81; audited AR shows 18,119.81 after retention)
hist['ndcf'] = {'FY24': 11257.52, 'FY25': 13062.95, 'FY26': 18991.81}
hist['navpu'] = {y: O['nav_per_unit_fair_value_rs'][y] for y in YRS}

# Balance sheet
ham = lambda y: v(N, 'SCA_receivable_HAM_annuity_non_current_in_other_NC_fin_assets', y) + v(N, 'SCA_receivable_HAM_annuity_current_in_other_current_fin_assets', y)
put('unitcap', lambda y: v(B, 'unit_capital', y))
put('oeq', lambda y: s(B, ['other_equity', 'distribution_repayment_of_capital'], y))
put('nci', lambda y: v(B, 'non_controlling_interests', y))
put('debt', lambda y: s(B, ['borrowings_non_current', 'borrowings_current'], y))
put('oncl', lambda y: s(B, ['other_financial_liabilities_non_current', 'other_non_current_liabilities'], y))
put('mmr_prov', lambda y: v(B, 'provisions_non_current', y))
put('dtl', lambda y: v(B, 'deferred_tax_liabilities_net', y))
put('intang', lambda y: s(B, ['other_intangible_assets', 'capital_work_in_progress'], y))
put('ppe', lambda y: v(B, 'property_plant_and_equipment', y))
put('hamfa', lambda y: round(ham(y), 2))
put('goodwill', lambda y: v(B, 'goodwill', y))
put('otnca', lambda y: round(v(B, 'other_non_current_financial_assets', y) - v(N, 'SCA_receivable_HAM_annuity_non_current_in_other_NC_fin_assets', y)
                         + v(B, 'deferred_tax_assets_net', y) + v(B, 'non_current_tax_assets_net', y) + v(B, 'other_non_current_assets', y), 2))
put('recv', lambda y: v(B, 'trade_receivables', y))
put('cash', lambda y: s(B, ['cash_and_cash_equivalents', 'bank_balances_other_than_cash', 'current_investments'], y))
put('otca', lambda y: round(v(B, 'inventories', y) + v(B, 'other_current_financial_assets', y) - v(N, 'SCA_receivable_HAM_annuity_current_in_other_current_fin_assets', y)
                         + v(B, 'other_current_assets', y), 2))
put('pay', lambda y: s(B, ['trade_payables_msme', 'trade_payables_others'], y))
put('otcl', lambda y: s(B, ['other_financial_liabilities_current', 'other_current_liabilities', 'provisions_current', 'current_tax_liabilities_net'], y))

# Cash flow
put('cf_pbt', lambda y: v(C, 'profit_before_tax_starting_point', y))
put('cf_da', lambda y: s(C, ['depreciation_on_ppe', 'amortisation_of_intangible_assets'], y))
fin_keys = ['finance_cost', 'finance_cost_interest_on_term_loan_ncd_and_others', 'finance_cost_unwinding_NHAI_deferred_payment',
            'finance_cost_unwinding_provisions_and_fin_liabilities', 'finance_cost_unwinding_major_maintenance_provision',
            'finance_cost_finance_and_bank_charges', 'finance_cost_modification_loss_on_financial_liability']
put('cf_fin', lambda y: s(C, fin_keys, y))
put('cf_oi', lambda y: v(C, 'interest_income_from_bank_deposits', y))
put('cf_other', lambda y: round(v(C, 'operating_profit_before_working_capital_changes', y) - hist['cf_pbt'][y] - hist['cf_da'][y] - hist['cf_fin'][y] - hist['cf_oi'][y], 2))
put('cf_recv', lambda y: v(C, 'wc_trade_receivables', y))
put('cf_pay', lambda y: v(C, 'wc_trade_payables', y))
put('cf_ham', lambda y: v(C, 'wc_other_financial_assets', y))
put('cf_wcoth', lambda y: s(C, ['wc_inventories', 'wc_other_assets', 'wc_provisions', 'wc_other_financial_liabilities', 'wc_other_liabilities'], y))
put('cf_tax', lambda y: v(C, 'income_tax_paid_net_of_refund', y))
put('cf_capex', lambda y: v(C, 'acquisition_of_ppe_cwip_and_intangibles', y))
put('cf_int', lambda y: 0.0)
put('cf_invoth', lambda y: round(v(C, 'net_cash_from_investing_activities', y) - v(C, 'acquisition_of_ppe_cwip_and_intangibles', y), 2))
put('cf_units', lambda y: s(C, ['proceeds_from_issue_of_units', 'unit_issue_expenses'], y))
put('cf_borr', lambda y: v(C, 'proceeds_from_borrowings', y))
put('cf_repay', lambda y: v(C, 'repayment_of_borrowings', y))
put('cf_finpaid', lambda y: s(C, ['finance_costs_paid_interest_paid', 'processing_fees_paid'], y))
put('cf_dist', lambda y: v(C, 'distributions_paid_to_unitholders', y))
put('cf_ncidist', lambda y: v(C, 'dividend_paid_to_non_controlling_interests', y))
put('cf_finoth', lambda y: s(C, ['proceeds_from_issue_of_preference_shares', 'redemption_of_preference_shares'], y))
put('cf_open', lambda y: round(v(C, 'opening_cash_and_cash_equivalents', y) + v(C, 'cash_added_on_acquisition_of_subsidiaries', y), 2))

# Q1 FY27 actual (Apr–Jun 2026), added to FY27E P&L (valuation report covers Jul-26 to Mar-27)
q = 'Q1FY27'
q1_ebitda = v(P, 'profit_before_tax', q) + v(P, 'finance_costs_interest_on_term_loan_ncd_and_others', q) + v(P, 'finance_costs_other', q) \
    + v(P, 'depreciation_on_ppe', q) + v(P, 'amortisation_of_intangible_assets', q) - v(P, 'exceptional_items', q) \
    - (v(P, 'interest_income_from_bank_deposits', q) + v(P, 'profit_on_sale_of_assets_investments', q) + v(P, 'other_income', q))
q1 = dict(rev=v(P, 'revenue_from_operations', q), imfee=v(P, 'investment_manager_fees', q), trustexp=0.0, mmr=0.0, prem=0.0,
          ctax=v(P, 'current_tax', q), nci_pat=v(P, 'pat_attributable_to_non_controlling_interests', q))
q1['opex'] = round(q1['rev'] - q1_ebitda - q1['imfee'], 2)
units = {y: round(O['units_outstanding'][y] / 1e6, 4) for y in YRS}
out = dict(hist=hist, q1=q1, units=units, q1_ebitda=round(q1_ebitda, 2),
           assumptions=dict(debt_drhp=115483, aum_drhp=273391))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
# self-checks
for y in YRS:
    h = {k: hist[k][y] for k in hist}
    tel = h['unitcap'] + h['oeq'] + h['nci'] + h['debt'] + h['oncl'] + h['mmr_prov'] + h['dtl']
    tas = h['intang'] + h['ppe'] + h['hamfa'] + h['goodwill'] + h['otnca'] + h['recv'] + h['cash'] + h['otca'] - h['pay'] - h['otcl']
    ebitda = h['rev'] - h['opex'] - h['mmr'] - h['prem'] - h['imfee'] - h['trustexp']
    pbt = ebitda + h['oi'] - h['da'] - h['fin']
    print(y, 'BS diff', round(tel - tas, 2), '| EBITDA', round(ebitda, 1), '| PBT model', round(pbt, 1), 'reported', v(P, 'profit_before_tax', y),
          '| PAT', round(pbt - h['ctax'] - h['dtax'], 1), 'reported', v(P, 'profit_after_tax', y))
print('Q1', q1, 'EBITDA', round(q1_ebitda, 1))
