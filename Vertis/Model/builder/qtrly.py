"""Qtrly sheet for the Vertis model (as PGInvIT/IndiGrid models): quarterly consolidated P&L, Trust NDCF build-up,
distribution per unit and components, NAV. Source: quarterly result PDFs (extracted to qtr/q*.json)."""
import json, re
from vstyle import *
from fmt import _fill_row, _box, _check_style

QORDER = [f'Q{q}FY{y}' for y in (24, 25, 26, 27) for q in (1, 2, 3, 4)][:14]   # Q1FY24 .. Q2FY27


def qlabel(q):          # 'Q1FY25' -> '1QFY25'
    return q[1] + 'Q' + q[2:]


def fy_of(q):
    return 'FY' + q[-2:]


def merge(files, decl):
    """Prefer each quarter's own PDF (current column) over the prior-year comparative column."""
    out, src = {}, {}
    for f in files:
        try:
            d = json.load(open(f))
        except FileNotFoundError:
            continue
        for q, v in d.items():
            if not re.fullmatch(r'Q[1-4]FY\d\d', q):
                continue
            own = 'previous' not in str(v.get('column', '')).lower() and 'comparative' not in str(v.get('column', '')).lower() \
                and 'corresponding' not in str(v.get('column', '')).lower()
            if q not in out or (own and not src[q]):
                out[q], src[q] = v, own
    for q, v in out.items():
        pl = v.get('pl') or {}
        ol = pl.get('other_lines') or {}
        if pl and pl.get('exceptional_items') is None:
            imp = [(k, x) for k, x in ol.items() if 'mpairment' in k and isinstance(x, (int, float))]
            if imp:
                amt = sum(x for _, x in imp)
                pl['exceptional_items'] = -amt
                pl['total_expenses'] = round(pl['total_expenses'] - amt, 2)
    # distributions: fall back to the declared-distribution history already compiled (hist.json)
    for x in decl:
        q = 'Q' + x['period'][1] + x['period'][2:]
        qq = out.setdefault(q, {})
        if not qq.get('distribution'):
            qq['distribution'] = {}
        dd = qq['distribution']
        if dd.get('dpu_total') is None:
            dd['dpu_total'] = x['dpu']
        if dd.get('amount_rs_mn') is None:
            dd['amount_rs_mn'] = x['amount']
        if dd.get('declaration_date') is None:
            dd['declaration_date'] = x['declared']
    return out


PL = [('revenue_from_operations', 'Revenue from operations', True),
      ('interest_income_from_bank_deposits', 'Interest income from bank deposits', False),
      ('profit_on_sale_of_assets_investments', 'Profit on sale of assets / investments', False),
      ('other_income', 'Other income (incl. modification gain)', False),
      ('total_income', 'Total income', True),
      ('employee_benefits_expense', 'Employee benefits expense', False),
      ('operation_and_maintenance_expenses', 'Operation and maintenance expenses', False),
      ('provision_for_major_maintenance', 'Provision for major maintenance obligation', False),
      ('operating_expenses', 'Operating expenses', False),
      ('independent_consultancy_fees', 'Independent consultancy & project monitoring fees', False),
      ('insurance_expenses', 'Insurance expenses', False),
      ('project_management_fees', 'Project management fees', False),
      ('investment_manager_fees', 'Investment manager fees', False),
      ('management_support_services_fees', 'Management support services fees', False),
      ('valuation_expenses', 'Valuation expenses', False),
      ('audit_fees', 'Audit fees', False),
      ('trustee_fees', 'Trustee fees', False),
      ('rating_fees', 'Rating fees', False),
      ('csr', 'Corporate social responsibility', False),
      ('legal_and_professional', 'Legal and professional expenses', False),
      ('other_expenses', 'Other expenses', False),
      ('finance_costs_interest', 'Finance costs – interest on term loans / NCDs', False),
      ('finance_costs_other', 'Finance costs – other', False),
      ('depreciation_ppe', 'Depreciation on PPE', False),
      ('amortisation_intangibles', 'Amortisation of intangible assets', False),
      ('total_expenses', 'Total expenses', True),
      ('exceptional_items', 'Exceptional items', False),
      ('pbt', 'PBT (reported)', True),
      ('current_tax', 'Current tax (incl. earlier years)', False),
      ('deferred_tax', 'Deferred tax', False),
      ('total_tax', 'Total tax', False),
      ('pat', 'PAT (reported)', True),
      ('pat_unitholders', 'PAT attributable to unitholders', False),
      ('pat_nci', 'Non-controlling interest', False)]
ND = [('cfo_trust', 'Cash flow from operating activities of the Trust (A)'),
      ('spv_distributions', 'Add: Cash flows received from SPVs (distributions of NDCF)'),
      ('treasury_income', 'Add: Treasury income'),
      ('finance_cost', 'Less: Finance cost on borrowings'),
      ('debt_repayment', 'Less: Debt repayment at Trust level'),
      ('reserves', 'Add / (less): Reserves (DSRA / MMRA)')]
DI = [('dpu_total', 'DPU, Rs.', NUM2 if False else '0.0000', True),
      ('dpu_interest', '  of which: interest', '0.0000', False),
      ('dpu_dividend', '  of which: dividend', '0.0000', False),
      ('dpu_repayment_of_capital', '  of which: repayment of capital (SPV debt)', '0.0000', False),
      ('dpu_other_income', '  of which: other income', '0.0000', False)]


def _v(q, sec, key):
    x = q.get(sec, {}) or {}
    v = x.get(key)
    if key == 'current_tax' and sec == 'pl' and v is not None and x.get('tax_earlier_years'):
        v += x['tax_earlier_years']
    return v


def build_qtrly(ws, Q, tq=None, bs=None):
    qs = [q for q in QORDER if q in Q and (Q[q].get('pl') or Q[q].get('distribution'))]
    cols = {q: L(3 + i) for i, q in enumerate(qs)}
    last = 2 + len(qs)
    sheet_setup(ws, {'A': 2.7, 'B': 50, **{c: 9.6 for c in cols.values()}})
    rows = {}
    r = 2
    label(ws, r, 'Vertis Infrastructure Trust – Quarterly', bold=True, fill=None)
    r = 4

    def head(r, title):
        label(ws, r, title, bold=True)
        for q, c in cols.items():
            put(ws, f'{c}{r}', qlabel(q), bold=True, color=BLACK)
        return r + 1

    # ---------------- Consolidated P&L ----------------
    s0 = r
    r = head(r, 'Consolidated P&L, Rs. mn')
    for k, t, b in PL:
        label(ws, r, t, bold=b)
        for q, c in cols.items():
            v = _v(Q[q], 'pl', k)
            if v is not None:
                put(ws, f'{c}{r}', v, fmt=NUM1, bold=b, color=BLACK)
        rows[k] = r
        r += 1
    label(ws, r, 'Check: income − expenses + exceptional − PBT', italic=True)
    for c in cols.values():
        put(ws, f'{c}{r}', f'=ROUND({c}{rows["total_income"]}-{c}{rows["total_expenses"]}+N({c}{rows["exceptional_items"]})-{c}{rows["pbt"]},1)', fmt=NUM1)
    rows['chk_pl'] = r
    r += 2
    # model mapping (same definitions as Consolidated history)
    label(ws, r, 'Mapped to model lines (as Consolidated)', bold=True, italic=True)
    r += 1
    sm = lambda c, ks: '+'.join(f'N({c}{rows[k]})' for k in ks)
    maps = [('m_rev', 'Revenue', ['revenue_from_operations'], None),
            ('m_opex', 'Operating & maintenance expenses', ['employee_benefits_expense', 'operation_and_maintenance_expenses', 'operating_expenses',
                                                           'independent_consultancy_fees', 'insurance_expenses', 'project_management_fees', 'csr',
                                                           'legal_and_professional', 'other_expenses'], None),
            ('m_mmr', 'Major maintenance (MMR) provision', ['provision_for_major_maintenance'], None),
            ('m_imfee', 'Investment Manager fee', ['investment_manager_fees', 'management_support_services_fees'], None),
            ('m_trust', 'Other Trust-level expenses (valuation, audit, trustee, rating)', ['valuation_expenses', 'audit_fees', 'trustee_fees', 'rating_fees'], None)]
    for key, t, ks, _ in maps:
        label(ws, r, t)
        for c in cols.values():
            put(ws, f'{c}{r}', '=' + sm(c, ks), fmt=NUM1)
        rows[key] = r
        r += 1
    label(ws, r, 'EBITDA', bold=True)
    for c in cols.values():
        put(ws, f'{c}{r}', f'={c}{rows["m_rev"]}-SUM({c}{rows["m_opex"]}:{c}{rows["m_trust"]})', fmt=NUM1, bold=True)
    rows['m_ebitda'] = r
    r += 1
    label(ws, r, 'EBITDA margin, %', italic=True)
    for c in cols.values():
        put(ws, f'{c}{r}', f'=IFERROR({c}{rows["m_ebitda"]}/{c}{rows["m_rev"]},0)', fmt=PCT1, color=RED, italic=True)
    r += 1
    for key, t, ks in [('m_oi', 'Other income', ['interest_income_from_bank_deposits', 'profit_on_sale_of_assets_investments', 'other_income']),
                       ('m_da', 'Depreciation & amortisation (incl. exceptional items)', ['depreciation_ppe', 'amortisation_intangibles']),
                       ('m_fin', 'Finance costs', ['finance_costs_interest', 'finance_costs_other'])]:
        label(ws, r, t)
        for c in cols.values():
            put(ws, f'{c}{r}', '=' + sm(c, ks) + (f'-N({c}{rows["exceptional_items"]})' if key == 'm_da' else ''), fmt=NUM1)
        rows[key] = r
        r += 1
    label(ws, r, 'PBT', bold=True)
    for c in cols.values():
        put(ws, f'{c}{r}', f'={c}{rows["m_ebitda"]}+{c}{rows["m_oi"]}-{c}{rows["m_da"]}-{c}{rows["m_fin"]}', fmt=NUM1, bold=True)
    rows['m_pbt'] = r
    r += 1
    label(ws, r, 'Check vs reported PBT', italic=True)
    for c in cols.values():
        put(ws, f'{c}{r}', f'=ROUND({c}{rows["m_pbt"]}-{c}{rows["pbt"]},1)', fmt=NUM1)
    rows['chk_pbt'] = r
    r += 1
    from consol import R as CR, HC as CHC
    label(ws, r, 'Check: Σ 4 quarters PBT − annual PBT (Consolidated)', italic=True)
    for fy, hc in CHC.items():
        cs = [cols.get(f'Q{i}{fy}') for i in range(1, 5)]
        if all(cs):
            put(ws, f'{cs[3]}{r}', f'=ROUND(SUM({cs[0]}{rows["pbt"]}:{cs[3]}{rows["pbt"]})-Consolidated!{hc}{CR["pbt"]},0)', fmt=NUM1)
    rows['chk_fy'] = r
    s0e = r
    r += 2

    # ---------------- Trust NDCF ----------------
    s1 = r
    r = head(r, 'Quarterly NDCF build-up (Trust), Rs. mn')
    for k, t in ND:
        label(ws, r, t)
        for q, c in cols.items():
            v = _v(Q[q], 'ndcf_trust', k)
            if v is not None:
                put(ws, f'{c}{r}', v, fmt=NUM1, color=BLACK)
        rows['nd_' + k] = r
        r += 1
    label(ws, r, 'NDCF as per SEBI guidelines (C)', bold=True)
    for q, c in cols.items():
        if Q[q].get('ndcf_trust'):
            put(ws, f'{c}{r}', f'=SUM({c}{rows["nd_cfo_trust"]}:{c}{rows["nd_reserves"]})', fmt=NUM1, bold=True)
    rows['nd_C'] = r
    r += 1
    label(ws, r, 'Amount released / (retained) by the Trust (D)')
    for q, c in cols.items():
        v = _v(Q[q], 'ndcf_trust', 'amount_released_retained')
        if v is not None:
            put(ws, f'{c}{r}', v, fmt=NUM1, color=BLACK)
    rows['nd_D'] = r
    r += 1
    label(ws, r, 'NDCF distributable (E = C + D)', bold=True)
    for q, c in cols.items():
        if Q[q].get('ndcf_trust'):
            put(ws, f'{c}{r}', f'={c}{rows["nd_C"]}+N({c}{rows["nd_D"]})', fmt=NUM1, bold=True)
    rows['nd_E'] = r
    r += 1
    label(ws, r, 'NDCF (E) as reported')
    for q, c in cols.items():
        v = _v(Q[q], 'ndcf_trust', 'ndcf_after_retention')
        if v is not None:
            put(ws, f'{c}{r}', v, fmt=NUM1, color=BLACK)
    rows['nd_rep'] = r
    r += 1
    label(ws, r, 'Check', italic=True)
    for q, c in cols.items():
        if Q[q].get('ndcf_trust'):
            put(ws, f'{c}{r}', f'=ROUND({c}{rows["nd_E"]}-{c}{rows["nd_rep"]},0)', fmt=NUM1)
    rows['chk_nd'] = r
    s1e = r
    r += 2

    # ---------------- Distribution ----------------
    s2 = r
    r = head(r, 'Distribution per unit and components')
    for k, t, fmt, b in DI:
        label(ws, r, t, bold=b)
        for q, c in cols.items():
            dd = Q[q].get('distribution') or {}
            v = dd.get(k)
            if v is None and k == 'dpu_repayment_of_capital':
                v = dd.get('dpu_repayment_of_capital_derived')
            if v is not None:
                put(ws, f'{c}{r}', v, fmt=fmt, bold=b, color=BLACK)
        rows['di_' + k] = r
        r += 1
    label(ws, r, 'Declaration date')
    for q, c in cols.items():
        v = (Q[q].get('distribution') or {}).get('declaration_date')
        if v:
            put(ws, f'{c}{r}', str(v)[:11], color=BLACK)
    r += 1
    label(ws, r, 'Distribution amount, Rs. mn (as disclosed)', bold=True)
    for q, c in cols.items():
        v = (Q[q].get('distribution') or {}).get('amount_rs_mn')
        if v is not None:
            put(ws, f'{c}{r}', v, fmt=NUM1, bold=True, color=BLACK)
    rows['di_amt'] = r
    r += 1
    label(ws, r, 'Units outstanding at quarter end, mn', note='Blank where not disclosed in the quarter PDF')
    for q, c in cols.items():
        v = Q[q].get('units_outstanding')
        if v:
            put(ws, f'{c}{r}', round(v / 1e6, 4), fmt=NUM1, color=BLACK)
    rows['units'] = r
    r += 1
    label(ws, r, 'Units entitled to the distribution, mn (amount ÷ DPU)', note='Differs from quarter-end units where units were issued before the record date (e.g. Q3FY25 preferential allotment)')
    for c in cols.values():
        put(ws, f'{c}{r}', f'=IFERROR({c}{rows["di_amt"]}/{c}{rows["di_dpu_total"]},0)', fmt=NUM1)
    rows['units_ent'] = r
    r += 1
    label(ws, r, 'Payout: distribution / NDCF (E)', italic=True)
    for q, c in cols.items():
        if Q[q].get('ndcf_trust'):
            put(ws, f'{c}{r}', f'=IFERROR({c}{rows["di_amt"]}/{c}{rows["nd_E"]},0)', fmt=PCT1, color=RED, italic=True)
    s2e = r
    r += 2

    # ---------------- NAV ----------------
    s3 = r
    r = head(r, 'Net asset value per unit (reported), Rs.')
    for k, t in (('nav_fv_per_unit', 'NAV – fair value'), ('nav_book_per_unit', 'NAV – book value')):
        label(ws, r, t)
        for q, c in cols.items():
            v = Q[q].get(k)
            if v is not None:
                put(ws, f'{c}{r}', v, fmt=NUM2, color=BLACK)
        rows[k] = r
        r += 1
    s3e = r - 1

    secs = [(s0, s0e), (s1, s1e), (s2, s2e), (s3, s3e)]
    # ---------------- Consolidated balance sheet: 31-Mar-26 and 30-Sep-26 (H1 FY27) ----------------
    if bs:
        r += 1
        s5 = r
        label(ws, r, 'Consolidated balance sheet, Rs. mn (Q2 FY27 results)', bold=True)
        bcols = {'Q4FY26': '31-Mar-26', 'Q2FY27': '30-Sep-26'}
        for q, t in bcols.items():
            put(ws, f'{cols[q]}{r}', t, bold=True, color=BLACK, align='right')
        r += 1
        cN, cP = cols['Q4FY26'], cols['Q2FY27']
        tots = {}
        for item in bs['lines']:
            if item[0] == 'sub':
                _, key, t, members = item
                label(ws, r, t, bold=True)
                for c in (cN, cP):
                    put(ws, f'{c}{r}', '=' + '+'.join(f'{c}{rows[m]}' for m in members), fmt=NUM, bold=True, color=BLACK)
                rows[key] = r
            elif item[0] == 'chk':
                _, key, t, a_, b_ = item
                label(ws, r, t, italic=True)
                for c in (cN, cP):
                    put(ws, f'{c}{r}', f'=ROUND({c}{rows[a_]}-{c}{rows[b_]},0)', fmt=NUM, color=BLACK)
                rows[key] = r
            else:
                key, t, v26, v27 = item
                label(ws, r, t)
                put(ws, f'{cN}{r}', v26, fmt=NUM, color=BLACK)
                put(ws, f'{cP}{r}', v27, fmt=NUM, color=BLACK)
                rows['bs_' + key] = r
            r += 1
        r += 1
        label(ws, r, 'H1 FY27 items used in Consolidated FY27E', bold=True)
        r += 1
        label(ws, r, 'Net borrowings drawn in H1 FY27 (30-Sep-26 − 31-Mar-26)', note='Used in Consolidated: FY27E debt addition, debt schedule, interest on cash')
        put(ws, f'{cP}{r}', f'={cP}{rows["bs_debt"]}-{cN}{rows["bs_debt"]}', fmt=NUM, color=BLACK)
        rows['h1_netdraw'] = r
        r += 1
        label(ws, r, 'Dividend paid to non-controlling interest (GRICL), H1 FY27', note='Q2 FY27 results – cash flow statement; used in Consolidated FY27E NCI dividend')
        put(ws, f'{cP}{r}', bs['nci_div'], fmt=NUM, color=BLACK)
        rows['h1_ncidiv'] = r
        r += 1
        secs.append((s5, r - 1))
        _check_style(ws, rows['bs_chk'], range(3, last + 1))
    # ---------------- Toll traffic (YoY, per investor presentations) ----------------
    if tq and tq.get('quarterly'):
        r += 1
        s4 = r
        r = head(r, 'Toll traffic and revenue growth, YoY (investor presentations)')
        names = [('NTEPL', 'NTEPL'), ('GEPL', 'GEPL'), ('DBCPL', 'DBCPL'), ('GRICL_AM', 'GRICL – Ahmedabad Mehsana'), ('GRICL_VH', 'GRICL – Vadodara Halol'),
                 ('STPL_TN', 'STPL – Tada Nellore'), ('STPL_NI', 'STPL – Nandigama Ibrahimpatnam'), ('UTPL', 'UTPL'), ('JPEPL', 'JPEPL'), ('BNHPL', 'BNHPL'),
                 ('UEPL', 'UEPL')]
        for key, t in names:
            qd = tq['quarterly'].get(key) or {}
            if not qd:
                continue
            for fld, sfx in (('traffic_growth_yoy', 'traffic growth'), ('revenue_growth_yoy', 'revenue growth')):
                label(ws, r, f'{t} – {sfx}', bold=fld == 'traffic_growth_yoy')
                for q, c in cols.items():
                    v = (qd.get(q) or {}).get(fld)
                    if v is not None:
                        put(ws, f'{c}{r}', v, fmt=PCT1, color=BLACK)
                r += 1
        pq = tq.get('portfolio_quarterly') or {}
        if pq:
            label(ws, r, 'Portfolio – traffic growth (AUM weighted)', bold=True)
            for q, c in cols.items():
                v = (pq.get(q) or {}).get('traffic_growth_aum_weighted')
                if v is not None:
                    put(ws, f'{c}{r}', v, fmt=PCT1, color=BLACK, bold=True)
            r += 1
        secs.append((s4, r - 1))
    # formatting: as Consolidated (all actuals → dark grey), white gap rows between sections
    for a, b in secs:
        for rr in range(a, b + 1):
            _fill_row(ws, rr, list(range(2, last + 1)), [])
        _box(ws, a, range(2, last + 1))
    for k in ('chk_pl', 'chk_pbt', 'chk_fy', 'chk_nd'):
        _check_style(ws, rows[k], range(3, last + 1))
    rows['_have_nd'] = {q for q in qs if Q[q].get('ndcf_trust')}
    rows['_have_di'] = {q for q in qs if (Q[q].get('distribution') or {}).get('amount_rs_mn') is not None}
    ws.freeze_panes = 'C5'
    return cols, rows


def qsum(cols, row, fy, have=None):
    """Formula fragment: sum of the four quarters of FY ('FY25') on the Qtrly sheet, or None if not all four exist."""
    cs = [cols.get(f'Q{i}{fy}') for i in range(1, 5)]
    if not all(cs) or row is None or (have is not None and not all(f'Q{i}{fy}' in have for i in range(1, 5))):
        return None
    return f"SUM(Qtrly!{cs[0]}{row}:{cs[3]}{row})"
