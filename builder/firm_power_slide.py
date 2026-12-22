"""Part 3 (Outlook) slide: cost of new firm power by technology.
Data: /home/user/Power/Cost_of_Firm_Power.xlsx, sheet 'Summary' (built from sheet 'Data').
Usage: import firm_power_slide as FP; FP.firm_power(B)"""
import openpyxl

XLSX = '/home/user/Power/Cost_of_Firm_Power.xlsx'
NAVY = '336699'


def _summary(path=XLSX):
    ws = openpyxl.load_workbook(path, data_only=True)['Summary']
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] and isinstance(r[1], (int, float)) and r[4]:
            out[r[0]] = dict(lo=r[1], hi=r[2], typ=r[3], unit=r[4])
    return out


def _rng(lo, hi, d=1):
    return f"{lo:.{d}f}" if abs(hi - lo) < 0.05 else f"{lo:.{d}f}–{hi:.{d}f}"


def firm_power(B, path=XLSX):
    S = _summary(path)
    g = lambda k: S[k]
    coal, rtc, fdre, peak, sol = g('New coal (state long-term PPAs)'), g('RTC RE'), g('FDRE'), g('Peak / assured-peak RE'), g('Solar + storage')
    nuc, hyd, gt, gsp = g('Nuclear (new NPCIL units)'), g('New large hydro (Parbati-II)'), g('Gas on term LNG (fuel only)'), g('Gas on spot LNG (fuel only)')
    b2, b4 = g('Standalone BESS, 2-hour'), g('Standalone BESS, 4-hour')
    psec, psj, pms = g('Pumped storage - SECI PSP-I (8h)'), g('Pumped storage - SJVN (8h)'), g('Pumped storage - MSEDCL/Torrent (8h)')
    iex_eve = g('IEX DAM non-solar hours')['typ']

    # per-unit options, lowest to highest (hbar draws the first category at the bottom, so reverse)
    bars = [('Solar + 2–4h storage', sol), ('FDRE', fdre), ('RTC renewables', rtc), ('Nuclear (new units)', nuc),
            ('New coal', coal), ('Peak-supply renewables', peak), ('New hydro (Parbati-II)', hyd),
            ('Gas, term LNG (fuel only)', gt), ('Gas, spot LNG (fuel only)', gsp)]
    cats = [f"{n} ({_rng(v['lo'], v['hi'], 2)})" if v['hi'] - v['lo'] >= 0.05 else n for n, v in bars]
    vals = [v['typ'] for _, v in bars]

    b2o, b4o = g('Standalone BESS, 2-hour (FY26)'), g('Standalone BESS, 4-hour (FY26)')
    rows = [['Battery (BESS), FY26 awards', '2', f"{_rng(b2o['lo'], b2o['hi'], 2)} a month", 'FY26'],
            ['Battery (BESS), FY26 awards', '4', f"{_rng(b4o['lo'], b4o['hi'], 2)} a month", 'FY26'],
            ['Battery (BESS), FY27 awards', '2', f"{_rng(b2['lo'], b2['hi'], 2)} a month", 'Apr–Nov 26'],
            ['Battery (BESS), FY27 awards', '4', f"{_rng(b4['lo'], b4['hi'], 2)} a month", 'Apr–Nov 26'],
            ['Pumped storage – MSEDCL (Torrent)', '8', f"{pms['typ']:.1f} a year", 'Oct-24'],
            ['Pumped storage – SECI (Greenko, Torrent, Tata)', '8', f"{_rng(psec['lo'], psec['hi'], 1)} a year", 'Jul-26'],
            ['Pumped storage – SJVN (six developers)', '8', f"{_rng(psj['lo'], psj['hi'], 1)} a year", 'Nov-26']]

    B.slide('Outlook', 'Capacity',
        f"Cost of Firm Power – new coal is signed at Rs{coal['lo']:.1f}–{coal['hi']:.1f}/kWh, in line with round-the-clock renewables (Rs{rtc['typ']:.1f}) and below peak-supply renewables (Rs{peak['typ']:.1f}); gas costs Rs{gt['typ']:.0f}–{gsp['typ']:.0f}/kWh in fuel alone",
        [{'kind': 'hbar', 'title': 'Tariff of New Firm Power by Technology, Rs/kWh (range in brackets)', 'cats': cats[::-1],
          'series': [('Rs/kWh', vals[::-1])], 'fmt': '0.0', 'colors': [NAVY], 'gap': 40, 'legend': False},
         {'kind': 'table', 'title': 'Storage Is Paid per MW: Signed Tariffs, Rs mn per MW', 'header': ['Contract', 'Hours', 'Tariff, Rs mn/MW', 'Awarded'],
          'rows': rows, 'widths': [1.68, 0.47, 1.1, 0.75], 'font': 9, 'align': [1, 2, 2, 2], 'max_row': 0.06}],
        [f"New coal: nine state awards since Mar-25 (~16GW) at Rs{coal['lo']:.2f}–{coal['hi']:.2f}/kWh; ~Rs4.2 is a fixed charge and fuel is passed through, so the cost rises with coal prices",
         f"Round-the-clock renewables average Rs{rtc['typ']:.1f}/kWh and FDRE Rs{fdre['typ']:.1f}, fixed for 25 years; contracts that guarantee evening-peak supply cost Rs{peak['lo']:.1f}–{peak['hi']:.1f}",
         f"Nuclear and hydro are no cheaper: RAPP 7–8 starts at ~Rs{nuc['lo']:.1f}/kWh, Kudankulam 3–4 is indicated at Rs{nuc['hi']:.1f} and NHPC's Parbati-II at ~Rs{hyd['typ']:.1f}",
         f"Gas on LNG costs Rs{gt['typ']:.0f}–{gsp['typ']:.1f}/kWh in fuel alone, against a Rs{iex_eve:.2f} average evening price on IEX; 2-hour batteries now cost Rs{b2['lo']:.2f}–{b2['hi']:.2f}mn/MW a month"],
        'Source: CERC, SERCs, SECI, SJVN, company filings, Bloomberg, IEX, media reports, Avendus Spark Research',
        layout='2side',
        note=("Cost_of_Firm_Power.xlsx (sheets Data, Summary, Sources, Not verified). Coal: capacity-weighted tariff of nine long-term state awards Mar-25 to Oct-26 "
              "(UPPCL 5.383, BSPGCL 6.075, MPPMCL 5.838 Adani / 5.829 Torrent, APDCL 6.30, WBSEDCL Salboni 5.45 / 5.81, MSEDCL 5.30, UPCL 5.746; fixed charge Rs4.16-4.22 where disclosed). "
              "RE: Renewable Bids Master, capacity-weighted discovered tariffs of awards in FY26 and Apr-Nov 26; Solar + ESS awards at >= Rs5/kWh (assured-peak supply) grouped with peak power; RUMSL Morena solar+ESS moved from FDRE to solar + storage. "
              "Nuclear: RAPP 7-8 tentative first-year base tariff 483 paise/kWh (DERC order 15-Sep-25); Kudankulam 3-4 DAE indicative Rs5.9179 (DT Next, 23-Mar-26); bar = simple average. "
              "Hydro: CERC order 718/GT/2025 (5-Feb-26), AFC claimed FY27 Rs24,625mn / design energy 3,124.6MU (75% interim = Rs5.9). "
              "Gas: fuel only = price x 7,000 Btu/kWh x Rs88/$; JKM Nov-26 $28.41 (Bloomberg), Japan LNG import $16.66 (World Bank); excludes regas, transport and plant fixed cost. "
              "BESS: signed Rs/MW/month tariffs of standalone awards Apr-Nov 26 (bare numbers in master read as Rs lakh/MW/month). PSP: SECI equivalent total storage cost Rs13.49-13.51mn/MW/yr (annual fixed charge Rs10.8-11.0mn); "
              "SJVN Rs14.1-14.5mn/MW/yr as reported; MSEDCL-Torrent annual revenue Rs16,800mn for 2,000MW (Torrent Q2FY27 presentation). IEX: DAM non-solar hours average Apr-Nov 26."))
