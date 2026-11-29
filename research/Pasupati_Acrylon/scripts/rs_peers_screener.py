"""Restructure 29-Nov-2026: peer multiples from Screener (https://www.screener.in/company/<code>/, standalone page).
Downloads each page (and the 'Other Assets' schedule for cash) into <dir> if missing, then parses:
price, market cap, trailing P/E, book value (-> P/BV), TTM operating profit (sum of last 4 quarters; excludes other income,
same basis as PAL's EBITDA), latest borrowings, investments and cash equivalents (-> EV/EBITDA).
EV = market cap + borrowings - cash equivalents - investments (the peers' investments are mostly liquid funds; Cosmo First's
include subsidiaries - flagged). Derived, not a Screener-printed ratio: to be checked on Bloomberg.
Usage: python3 -I rs_peers_screener.py <dir> <out.json>"""
import re, json, sys, os, subprocess, statistics

D, OUT = sys.argv[1:3]
CODES = ['PASUPTAC', 'VARDHACRLC', 'GULPOLY', 'COSMOFIRST', 'INDIANACRY', 'JINDALPOLY', 'POLYPLEX', 'UFLEX', 'GLOBUSSPR']
UA = 'Mozilla/5.0'


def get(url, fn):
    if not os.path.exists(fn):
        subprocess.run(['curl', '-s', '-L', '-A', UA, '-o', fn, url], check=True)
    return open(fn, errors='replace').read()


def num(s):
    s = re.sub(r'<.*?>', '', s, flags=re.S).replace(',', '').replace('₹', '').replace('%', '').strip()
    try:
        return float(s)
    except ValueError:
        return None


def table(t, sec):
    i = t.find(f'id="{sec}"'); s = t[i:]; s = s[:s.find('</table>')]
    hdr = [re.sub(r'\s+', ' ', re.sub('<.*?>', '', h)).strip() for h in re.findall(r'<th[^>]*>(.*?)</th>', s, re.S)]
    rows = {}
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', s, re.S):
        cells = re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)
        if not cells: continue
        lab = re.sub(r'\s+', ' ', re.sub('<.*?>', '', cells[0], flags=re.S)).replace('&nbsp;', '').replace('+', '').strip()
        rows[lab] = [num(c) for c in cells[1:]]
    return hdr[1:], rows


res = {}
for c in CODES:
    t = get(f'https://www.screener.in/company/{c}/', os.path.join(D, f'{c}.html'))
    ul = re.search(r'<ul id="top-ratios">(.*?)</ul>', t, re.S).group(1)
    top = {n.strip(): num(v) for n, v in re.findall(r'<span class="name">\s*(.*?)\s*</span>.*?<span class="nowrap value">(.*?)</span>', ul, re.S)}
    dt = re.search(r'font-size-11 font-weight-500">\s*(\d{1,2} \w{3})\s*- close price', t)
    name = re.search(r'<title>(.*?) share price', t, re.S).group(1).strip()
    cid = re.search(r'data-company-id="(\d+)"', t).group(1)
    qh, q = table(t, 'quarters'); bh, b = table(t, 'balance-sheet')
    op = q.get('Operating Profit') or []
    ttm_op = sum(x for x in op[-4:] if x is not None) if len(op) >= 4 else None
    sch = json.loads(get(f'https://www.screener.in/api/company/{cid}/schedules/?parent=Other%20Assets&section=balance-sheet&consolidated=',
                         os.path.join(D, f'{c}_otherassets.json')))
    cash_s = sch.get('Cash Equivalents', {})
    last_bs = bh[-1]
    cash_date = last_bs if last_bs in cash_s else (list(cash_s)[-1] if cash_s else None)
    cash = num(cash_s[cash_date]) if cash_date else None
    borr = b.get('Borrowings', [None])[-1]; inv = b.get('Investments', [None])[-1]
    mcap, price, pe, bv = top.get('Market Cap'), top.get('Current Price'), top.get('Stock P/E'), top.get('Book Value')
    ev = mcap + (borr or 0) - (cash or 0) - (inv or 0) if mcap is not None else None
    res[c] = dict(name=name, url=f'https://www.screener.in/company/{c}/', basis='standalone (Screener default page)', price_date=dt.group(1) if dt else None,
                  price=price, mcap=mcap, pe=pe, book_value=bv, pbv=(price / bv if (price and bv and bv > 0) else None),
                  ttm_quarters=qh[-4:], ttm_op=ttm_op, bs_date=last_bs, borrowings=borr, investments=inv, cash=cash, ev=ev,
                  cash_date=cash_date, ev_gross=(mcap + (borr or 0) - (cash or 0) if mcap is not None else None),
                  ev_ebitda=(ev / ttm_op if (ev is not None and ttm_op and ttm_op > 0) else None))
    r0 = res[c]; r0['ev_ebitda_gross'] = r0['ev_gross'] / ttm_op if (r0['ev_gross'] is not None and ttm_op and ttm_op > 0) else None
    r = res[c]
    print(f"{c:11s} {r['price_date']} px {price} mcap {mcap} PE {pe} BV {bv} P/BV {r['pbv'] and round(r['pbv'], 2)} TTM OP {ttm_op and round(ttm_op, 1)} "
          f"({qh[-4]}-{qh[-1]}) borr {borr} inv {inv} cash {cash} ({last_bs}) EV {ev and round(ev)} EV/EBITDA {r['ev_ebitda'] and round(r['ev_ebitda'], 2)} (investments not netted {r['ev_ebitda_gross'] and round(r['ev_ebitda_gross'], 2)}; cash {r['cash_date']})")
json.dump(res, open(OUT, 'w'), indent=1)
