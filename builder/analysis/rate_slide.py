"""Interest-rate sensitivity slide: company-disclosed (FY26 annual reports) PAT impact of +100bp."""
TAX = 0.25
# name, type, disclosed +50bp PBT impact (Rs cr, net of capitalised), FY26 PAT Rs bn, FY26 debt Rs bn, FY26 EBITDA Rs bn, label pos
C = [('Adani Green', 'F', 412.0, 16.5, 983.7, 107.7, 'left'), ('ACME Solar', 'F', 89.48, 5.0, 189.9, 17.8, 'right'),
     ('JSW Energy', 'F', 286.62, 22.4, 758.5, 100.6, 'left'), ('NTPC Green', 'F', 139.49 - 72.48, 5.2, 292.6, 24.8, 'below'),
     ('Tata Power', 'M', 208.05, 37.5, 711.2, 131.0, 'right'), ('SJVN', 'M', 155.52, 6.4, 321.0, 33.5, 'right'),
     ('Torrent Power', 'M', 42.73, 24.2, 137.0, 55.4, 'above'), ('NTPC', 'R', 695.81 - 93.38, 270.5, 2673.0, 552.9, 'below'),
     ('Power Grid', 'R', 0.0, 159.3, 1480.1, 379.8, 'left'), ('NHPC', 'R', 0.0, 37.7, 521.0, 52.4, 'above')]
HIT = {n: v * 2 * (1 - TAX) / 100 / p * 100 for n, t, v, p, d, e, _ in C}
# FY26 net debt / EBITDA from each company model (consolidated sheet)
NDE = {'Adani Green': 8.88, 'ACME Solar': 7.20, 'JSW Energy': 6.64, 'NTPC Green': 11.57, 'Tata Power': 4.29, 'SJVN': 8.83,
       'Torrent Power': 2.06, 'NTPC': 4.69, 'Power Grid': 3.66, 'NHPC': 9.26}
LEV = NDE

def rate_sens(B):
    g = []
    for code, name, col in (('F', 'Fixed-tariff developers', '336699'), ('M', 'Mixed: regulated + competitive', 'FFC000'), ('R', 'Mostly regulated', 'A5A5A5')):
        g.append((name, col, [(round(LEV[n], 2), round(HIT[n], 1), 1, f'{n} {HIT[n]:.0f}%', pos) for n, t, v, p, d, e, pos in C if t == code]))
    h = HIT
    B.slide('Sector Valuation', 'Capacity',
        f"Interest-Rate Sensitivity – a 1% rise in rates cuts FY26 PAT by {h['JSW Energy']:.0f}–{h['Adani Green']:.0f}% for renewables developers, but 0–{h['NTPC']:.0f}% for regulated utilities",
        [dict(kind='bubble', title='Fall in FY26 PAT if Interest Rates Rise 1% vs Net Debt / EBITDA (FY26)', groups=g,
              xtitle='Net debt / EBITDA, FY26 (x)', ytitle='Fall in FY26 PAT for a 1% rate rise (%)', xfmt='0"x"', yfmt='0"%"',
              xmin=0, xmax=14, xmajor=2, ymin=-5, ymax=45, ymajor=5, scatter=True)],
        [f"A 1% rise in rates cuts FY26 PAT of Adani Green by {h['Adani Green']:.0f}% and ACME by {h['ACME Solar']:.0f}%: 84–94% of their debt is floating-rate, tariffs are fixed and net debt is 7–9x EBITDA",
         f"JSW Energy ({h['JSW Energy']:.0f}%) has ~75% floating-rate debt; NTPC Green ({h['NTPC Green']:.0f}%) is lower than its debt suggests, as about half the extra interest is capitalised",
         f"Power Grid and NHPC recover interest through CERC tariff (0%); NTPC and Torrent Power ({h['NTPC']:.0f}% each) carry less debt against profit; NTPC, SJVN and Tata Power figures include regulated plants, so overstate the risk",
         "As new plants start earning, the FY28E hit falls to ~20% for Adani Green, ~17% for ACME and ~10% for NTPC Green"],
        "Source: Company FY26 annual reports (consolidated interest-rate sensitivity), Avendus Spark Research. Impact = company-disclosed fall in PBT for a 0.5% rise x2, less 25% tax, as % of FY26 PAT; NTPC and NTPC Green exclude interest stated as capitalised; Power Grid and NHPC = 0% as they state interest is recovered through CERC tariff",
        layout='1')
