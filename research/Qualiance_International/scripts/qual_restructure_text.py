"""29-Nov-2026 restructure: label fixes on Valuations (rating thresholds now read from a BUY) and a Sources row for the peers.
Usage: qual_restructure_text.py <model.xlsx>"""
import sys, openpyxl
from openpyxl.styles import Font
p = sys.argv[1]; wb = openpyxl.load_workbook(p); v = wb['Valuations']
v['B77'] = 'CMP above which the base would be SELL (Rs.) = base target / 0.95'
v['B78'] = 'CMP above which the base would fall from BUY to HOLD (Rs.) = base target / 1.15'
v['B74'] = 'Upside minus the SELL line (-5%), percentage points'
v['B75'] = 'Distance to the BUY line (+15%), percentage points of upside (negative = already above it)'
s = wb['Sources']
s['A8'] = 'Peers (29-Nov-2026)'
s['B8'] = ('Screener, fetched 29-Nov-2026; prices = NSE close 27-Nov-2026. Consolidated pages https://www.screener.in/company/GOKEX/consolidated/, /SPAL/consolidated/, '
           '/KPRMILL/consolidated/, /PGIL/consolidated/ (standalone pages for the memo P/E). Trailing P/E and book value from the top ratios; EV/EBITDA computed from '
           'market cap + Sep-2026 borrowings - Sep-2026 cash equivalents over the last four quarters of operating profit. Qualiance close Rs.126.00 (27-Nov-2026) from '
           'https://www.screener.in/company/QUALIANCE/. RHP peers and P/E at 21-Aug-2026 prices: Prospectus p.77-78.')
s['A8'].font = s['A7'].font.copy(); s['B8'].font = s['B7'].font.copy(); s['B8'].alignment = s['B7'].alignment.copy()
wb.save(p)
