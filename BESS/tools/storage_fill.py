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
