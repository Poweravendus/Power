# Storage for awards where the tender states none: disclosed (planned/built) > ratio (blue, Inputs!D6:D7) > zero (non-BESS)
# Agreed with user Nov-26: bid configurations in CERC orders are tender floors (0.25 MWh/MW) and are not used.
T_NTPC2 = 'NTPC, 3000 MW, FDRE, ISTS-Connected RE Power Projects (Tranche II),Pan India, Oct 2023'
T_NTPC1 = 'NTPC, 1200 MW, RE Power (FDRE), May 2024'
T_NHPC2 = 'NHPC 1,200MW ISTS FDRE Project Tranche II'
T_SJ2 = 'SJVN, 1200 MW, FDRE II, Pan India, Mar 2024'
T_SJ3 = 'SJVN, 1200 MW, ISTS connected FDRE, Pan India, August 2024'
T_PEAK = '1200 MW ISTS- Connected With assured peak power supply in India ISTS-VII'
T_RTC1 = '400 MW ISTS connected Round the clock RE Power (RTC-1)'
T_MSE = 'MSEDCL 2500 MW RTC Maharashtra'
T_REMCL = 'REMCL, 1000 MW, RTC, Pan India, July2025'
T_RTC4 = 'SECI 1.2 GW, RTC, Pan India, November 2024'
T_RTC5 = 'SECI 1000 MW RTC TM Pan India March 2026'
FILL = {
 (T_NTPC2, 'Acme'): ('drop', 'ACME declined the partial 54 MW (CERC 226/AT/2024)'),
 (T_NTPC2, 'Juniper Green'): ('disc', None, 762.18, 'Juniper RHP (Axis Capital IPO note, Jul-26): Juniper Green Beta Six planned 762 MWh; bid config 60 MWh'),
 (T_NTPC2, 'BrightNight'): ('disc', None, 100, 'pv magazine India 15-Apr-25 (PPA release); bid config 50 MWh'),
 (T_NTPC2, 'Axis Energy'): ('ratio', 'FDRE', 'Bid config 75 MWh (CERC 226/AT/2024) = tender floor'),
 (T_NTPC2, 'Hero Solar Energy'): ('ratio', 'FDRE', 'Bid config 30 MWh (CERC 226/AT/2024)'),
 (T_NTPC2, 'ReNew'): ('ratio', 'FDRE', 'Bid config 100 MWh (CERC 226/AT/2024)'),
 (T_NTPC2, 'Serentica'): ('ratio', 'FDRE', 'Bid config 50 MWh (CERC 226/AT/2024)'),
 (T_NTPC2, 'Tata Power'): ('ratio', 'FDRE', 'Bid config 50 MWh (CERC 226/AT/2024)'),
 (T_NTPC1, 'Acme Solar'): ('ratio', 'FDRE', 'ACME Marigold Urja; only portfolio-level storage disclosed'),
 (T_NTPC1, 'Avaada Energy'): ('ratio', 'FDRE', 'Not disclosed (CERC 254/AT/2025)'),
 (T_NTPC1, 'Hexa Climate'): ('ratio', 'FDRE', 'Bid config 37.5 MW / 75 MWh (CERC 254/AT/2025)'),
 (T_NHPC2, 'Juniper Green'): ('disc', None, 700.37, 'Juniper RHP: Juniper Green Cosmic 875 MWh on 250 MW (incl. 50 MW greenshoe), pro-rated to 200 MW'),
 (T_NHPC2, 'Avaada Energy'): ('ratio', 'FDRE', 'Bid config 150 MW / 300 MWh for 1,200 MW incl. greenshoe (CERC 235/AT/2025)'),
 (T_NHPC2, 'Essar Renewables'): ('ratio', 'FDRE', 'BESS mentioned, not sized (SolarQuarter 4-Nov-26)'),
 (T_NHPC2, 'Hexa Climate'): ('ratio', 'FDRE', 'Not disclosed'),
 (T_NHPC2, 'Serentica'): ('ratio', 'FDRE', 'Not disclosed'),
 (T_SJ2, 'Juniper Green'): ('disc', None, 323.86, 'Juniper RHP: Juniper Green Bess Zeta planned 324 MWh'),
 (T_SJ2, 'Ganeko Solar (Zelestra)'): ('disc', None, 90, 'Saur Energy 21-Mar-25: ~250 MWdc solar + 180 MW wind + 90 MWh, Solapur'),
 (T_SJ2, 'Avaada Energy'): ('ratio', 'FDRE', 'Avaada Pugal 2,500 MWh not confirmed as this award'),
 (T_SJ2, 'Hero Solar Energy'): ('ratio', 'FDRE', 'Bid config 30 MW / 30 MWh (CERC 312/AT/2025)'),
 (T_SJ2, 'Renew'): ('ratio', 'FDRE', 'Not disclosed'),
 (T_SJ3, 'Renew'): ('zero', 'ReNew LoA lists no ESS: 100 MW solar + 150 MW wind (CERC 233/AT/2026)'),
 (T_SJ3, 'Dineshchandra R Agarwal'): ('ratio', 'FDRE', 'Not disclosed (CERC 233/AT/2026)'),
 (T_SJ3, 'EG Energy'): ('ratio', 'FDRE', 'Not disclosed'),
 (T_SJ3, 'Serentica'): ('ratio', 'FDRE', 'Not disclosed'),
 (T_SJ3, 'Tata Power'): ('ratio', 'FDRE', 'Not disclosed'),
 (T_PEAK, 'Greenko Energies Private Limited'): ('drop', 'Pumped hydro (Pinnapuram / Saundatti IREP) – moved out of BESS database'),
 (T_PEAK, 'Renew Solar Power Private Limited'): ('disc', 75, 150, 'ReNew 20-F FY26; LoA minimum 150 MWh (CERC 235/AT/2022). Koppal: 308 MW wind + 81 MW solar'),
 (T_RTC1, 'Renew Solar Power Private Limited'): ('disc', 25, 100, 'ReNew 20-F FY26 / renew.com: 25 MW / 100 MWh; mostly RE oversizing (741 MW wind + 400 MW solar)'),
 (T_MSE, 'Adani'): ('zero', 'INFERRED: RfP allows 49% non-RE supply; Adani pools Khavda solar with thermal. BESS not disclosed – at ratio this would be 5-10 GWh'),
 (T_REMCL, 'Bhalki Solar Power'): ('disc', None, 1000, 'pv magazine India 27-Mar-26: Rays Power Infra, >700 MW solar + wind, >1,000 MWh BESS'),
 (T_REMCL, 'ACME Solar Holdings'): ('ratio', 'RTC_NEW', 'BESS stated (solar + BESS), size not disclosed'),
 (T_REMCL, 'Ayana Renewables'): ('ratio', 'RTC_NEW', 'Not disclosed'),
 (T_REMCL, 'Jindal Green'): ('ratio', 'RTC_NEW', 'Not disclosed'),
 (T_REMCL, 'Purvah Green Power'): ('ratio', 'RTC_NEW', 'Not disclosed'),
 (T_REMCL, 'ReNew Power'): ('ratio', 'RTC_NEW', 'Not disclosed'),
 (T_RTC4, 'Hero Solar Energy'): ('disc', 75, 300, 'CERC 722/AT/2025 LoA: 175 MW solar + 160 MW wind + 75 MW / 300 MWh'),
 (T_RTC4, 'BC Jindal'): ('ratio', 'RTC_NEW', 'Solar + wind + BESS stated, not sized'),
 (T_RTC4, 'Hexa Climate'): ('ratio', 'RTC_NEW', 'ESS mandatory, not sized'),
 (T_RTC4, 'Sembcorp Green Infra'): ('ratio', 'RTC_NEW', 'Solar + wind + BESS stated, not sized'),
 (T_RTC5, 'Juniper Green Energy'): ('disc', None, 2200, 'pv magazine India 17-Aug-26: 795 MWp solar + 75 MW wind + 2,200 MWh (company-stated)'),
 (T_RTC5, 'EMIF II Holding V II Coöperatief W.A.'): ('ratio', 'RTC_NEW', 'Not disclosed'),
 (T_RTC5, 'Hero Future Energies'): ('ratio', 'RTC_NEW', 'ESS integrated, not sized'),
 (T_RTC5, 'Hexa Climate'): ('ratio', 'RTC_NEW', 'Not disclosed'),
 (T_RTC5, 'Purvah Green Power'): ('ratio', 'RTC_NEW', 'Not disclosed'),
 (T_RTC5, 'Rays Power Infra'): ('ratio', 'RTC_NEW', 'Not disclosed'),
 (T_RTC5, 'Resolven Four Energy'): ('ratio', 'RTC_NEW', 'Not disclosed'),
}
RATIO_CELL = {'FDRE': 'Inputs!$D$6', 'RTC_NEW': 'Inputs!$D$7'}
RATIO_VAL = {'FDRE': 2.46, 'RTC_NEW': 4.0}
FY_FIX = {T_NTPC2: 2025, T_SJ3: 2026}             # LoA dates 22-Apr-24 and 01-May-25
SEG_FIX = {T_RTC4: 'RTC'}                         # SECI RTC-IV filed as FDRE in master
TARIFF_FIX = {(T_NTPC1, 'Acme Solar'): 4.37}      # Marigold PPA (press, Oct-26) vs 4.70 in ACME deck
AWARD_FIX = {T_NTPC2: ('2024-04-22', 'LoA date 22-Apr-24 (CERC 226/AT/2024); master shows auction date'),
             T_SJ3: ('2025-05-01', 'LoA date 01-May-25 (CERC 233/AT/2026); master shows auction date'),
             T_RTC1: ('2020-06-01', 'Award date not in master; approx. (SECI RTC-I auction May-20, FY21 per master)')}
# Data fixes agreed Dec-26: rows removed from the database (master row #)
DROP_ROWS = {11: 'Duplicate of SECI ISTS-XVII (rows 3-7): same auction entered twice',
             12: 'Duplicate of SECI ISTS-XVII', 13: 'Duplicate of SECI ISTS-XVII', 14: 'Duplicate of SECI ISTS-XVII', 15: 'Duplicate of SECI ISTS-XVII',
             1056: 'Reliance SECI BESS-2 award cancelled (Reliance NU BESS debarred over fake bank guarantee)',
             1543: 'Greenko NTPC 500 MW / 3,000 MWh is pumped hydro, not BESS'}
# Company-guided timing overrides (Expected COD FY), Dec-26 research
COD_FIX = {47: (2028, 'ReNew Q1/Q2FY27 calls: FY27 BESS commissioning unlikely, "some amount" next year'),
           1159: (2028, 'ReNew: no FY27 BESS commissioning guided'),
           1184: (2028, 'ReNew: no FY27 BESS commissioning guided'),
           3: (2030, 'Reliance NU Suntech: Kurnool-IV grid connection from 30-May-2029 (Reliance Power FY26 annual report)')}
# Award size corrections (master row #): contracted MW, storage MW, storage MWh, source
SIZE_FIX = {986: (200, 200, 800, 'SECI FDRE-VI: only 200 MW (800 MWh) of the 2,000 MW / 8,000 MWh tender was awarded to Altra Xergi (O2 Power, JSW) at Rs 8.50/kWh – Mercom / Saur Energy / Renewable Watch, Jan-25. Master showed the full tender size.')}
# ---- ACME reconciliation to Q2FY27 presentation (Dec-26)
T_SJ1 = 'SJVN 1500MW, RE with ESS (FDRE), Pan India, June 2023'
ADD_ROWS = [  # awards in ACME's Q2FY27 portfolio table but missing from the master
 dict(seg='FDRE', scheme=T_SJ1, state='Pan India (ISTS)', bidder='ACME Sun Power (not in master)', group='Acme', src_row=90001, cmw=320, smw=None, smwh=None, est=None,
      tariff=4.38, fy_loa=None, scod_fy=None, award='2023-11-15', award_note='Not in master: ACME Q2FY27 PPT lists ACME Sun Power 320 MW SJVN FDRE at Rs 4.38; award date taken as SJVN FDRE-I'),
 dict(seg='FDRE', scheme='NHPC FDRE (ACME Urja One 250 MW, not in master)', state='Pan India (ISTS)', bidder='ACME Urja One (not in master)', group='Acme', src_row=90002, cmw=250, smw=None, smwh=None, est=None,
      tariff=4.33, fy_loa=None, scod_fy=None, award='2025-06-15', award_note='Not in master: ACME Q2FY27 PPT lists ACME Urja One 250 MW NHPC FDRE at Rs 4.33 (tariff adoption order reserved); award date approximated'),
]
FILL[('NHPC FDRE (ACME Urja One 250 MW, not in master)', 'ACME Urja One (not in master)')] = ('ratio', 'FDRE', 'Storage not disclosed – FDRE ratio, then scaled to ACME portfolio total')
SIZE_FIX.update({
 90001: (320, 300, 1404.32, 'ACME Sun Power built 300 MW / 1,404 MWh (ACME Reg.30 filings Mar-Jun-26)'),
 1210: (250, 250, 1103.39, 'ACME Surya Power built 250 MW / 1,103 MWh (ACME Reg.30 23-Mar-26 full size; release 23-Jul-26); master had 500 MWh'),
 1016: (250, 250, 1069, 'ACME Sigma Urja Neemri 250 MW / 1,069 MWh (ACME Reg.30); master had 500 MWh'),
 904: (50, 50.36, 209.03, 'ACME Sigma Urja Neemri – Tata Power-D FDRE built 50 MW / 209 MWh (Nov-26 filings)'),
 896: (220, 161.33, 322.67, 'ACME Q2FY27 PPT: Greentech Sixteen 220 MW (master 300 MW); storage pro-rata 600 MW + 440 MW / 880 MWh tender'),
})
TARIFF_FIX[('TPDDL, 250 MW, RE with ESS, Pan India, April 2025', 'ACME Solar Holdings')] = 4.43
DROP_ROWS[1187] = 'REMCL 750 MW RTC ACME 100 MW: not in ACME Q2FY27 portfolio (not signed / lapsed)'
ACME_SCALE = {1160: 'NHPC 680 MW (Venus + Hybrid Urja)', 1023: 'NTPC 400 MW (Marigold)', 73: 'SECI hybrid 380 MW (Urja One)', 90002: 'NHPC 250 MW (Urja One)',
              25: 'SECI 350 MW solar + ESS (Platinum Urja)', 896: 'MPPMCL 220 MW (Greentech Sixteen)'}
ACME_PORTFOLIO = 20000   # MWh, ACME Q2FY27 PPT: ~14 GWp + ~20 GWh (17 GWh PPA-signed UC + 2.3 GWh LoA, incl. merchant Suryodaya)
COD_FIX.update({883: (2027, 'ACME Greentech Seventh (Kelan + Sanawara) commissioning in tranches – Nov-26 filings; balance expected in FY27 (ACME plan 8+ GWh Q3, 12+ GWh Q4FY27)'),
                1016: (2027, 'ACME Sigma Urja Neemri: 883 of 1,069 MWh commissioned by 2-Dec-26; balance in FY27'),
                1160: (2027, 'ACME Hybrid Urja Mehar Nagar (NHPC FDRE): 357 of 1,120 MWh commissioned by 16-Dec-26; ACME plans 12+ GWh by Mar-27')})
