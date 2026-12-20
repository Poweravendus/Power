import sys, json, re
import pdfplumber

pdf_path, out_json = sys.argv[1], sys.argv[2]
pdf = pdfplumber.open(pdf_path)
COLS = ['sl', 'agency', 'spv', 'location', 'type', 'awarded', 'commissioned', 'uc', 'scod', 'acod']
rows = []
cur = None
for pi, p in enumerate(pdf.pages):
    words = p.extract_words(keep_blank_chars=False, use_text_flow=False)
    anti = [w for w in words if w['text'].startswith('Anticipated/')]
    if not anti:
        continue
    htop = anti[0]['top']
    rects = [r for r in p.rects if (r['bottom'] - r['top']) > 5 and (r['x1'] - r['x0']) > 10]
    # header cells: rects containing header top
    hdr = [r for r in rects if r['top'] - 2 <= htop <= r['bottom']]
    xs = sorted(set(round(r['x0']) for r in hdr))
    # dedupe close xs
    bx = []
    for x in xs:
        if not bx or x - bx[-1] > 8:
            bx.append(x)
    hb = max(r['bottom'] for r in hdr)
    right = max(round(r['x1']) for r in hdr)
    if len(bx) != 10:
        print('WARN page', pi + 1, 'cols', bx, file=sys.stderr)
    bounds = bx[1:] + [right + 50]
    minx = bx[0]
    bands = sorted(set((round(r['top'], 1), round(r['bottom'], 1)) for r in rects
                       if abs(r['x0'] - minx) < 3 and r['top'] >= hb - 1 and (r['x1'] - r['x0']) < 60))
    # dedupe bands
    bb = []
    for b in bands:
        if not bb or b[0] > bb[-1][1] - 1:
            bb.append(b)
    if not bb:
        print('WARN no bands page', pi + 1, file=sys.stderr)
    body = [w for w in words if w['top'] >= hb - 1]
    for (t, b) in bb:
        ws = [w for w in body if t - 1 <= (w['top'] + w['bottom']) / 2 <= b + 1]
        cells = {c: [] for c in COLS}
        for w in sorted(ws, key=lambda w: (round(w['top']), w['x0'])):
            xc = (w['x0'] + w['x1']) / 2
            ci = 0
            while ci < 9 and xc > bounds[ci]:
                ci += 1
            cells[COLS[ci]].append(w)
        def txt(ws):
            lines = []
            for w in ws:
                if lines and abs(w['top'] - lines[-1][0]) < 3:
                    lines[-1][1].append(w['text'])
                else:
                    lines.append([w['top'], [w['text']]])
            return '\n'.join(' '.join(l[1]) for l in lines)
        d = {c: txt(cells[c]) for c in COLS}
        if re.fullmatch(r'\d+', d['sl'].strip()):
            cur = dict(d, page=pi + 1)
            rows.append(cur)
        elif any(d[c] for c in COLS) and cur is not None:
            # continuation
            for c in COLS:
                if d[c]:
                    cur[c] = (cur[c] + '\n' + d[c]).strip()
            cur['cont_page'] = pi + 1
        elif any(d[c] for c in COLS):
            print('ORPHAN page', pi + 1, d, file=sys.stderr)
json.dump(rows, open(out_json, 'w'), indent=1)
print(len(rows), 'rows')
