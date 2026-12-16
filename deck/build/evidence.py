"""Build a highlighted evidence PDF: one page per claim, source page with the quoted text highlighted.
Usage: python3 evidence.py <spec.json> <out.pdf>
spec: [{"claim": str, "file": path, "page": int (1-based, PDFs), "find": [phrases], "verdict": str}]
A .txt file is laid out on a fresh page; "page" is ignored and phrases are highlighted in it."""
import sys, json, pymupdf
spec = json.load(open(sys.argv[1])); root = '/home/user/Power/ramayapatnam_docs/raw/'
out = pymupdf.open()
YEL = (1, 0.92, 0.2)
for s in spec:
    f = root + s['file']
    if s.get('model'):
        page = out.new_page(width=842, height=595)
        y = 86
        page.insert_text((24, y), f"{'Cell':<7}{'Line item':<44}{'Formula / input':<62}{'Value':>10}", fontname='cobo', fontsize=7.5); y += 14
        for c, lab, fml, val in s['model']:
            page.insert_text((24, y), f"{c:<7}{lab[:43]:<44}{str(fml)[:61]:<62}{val:>10}", fontname='cour', fontsize=7.5); y += 13
    elif f.endswith('.txt'):
        page = out.new_page(width=595, height=842)
        txt = open(f, encoding='utf-8', errors='ignore').read()
        lines = txt.splitlines()[:60]
        y = 90
        for i, ln in enumerate(lines, 1):
            page.insert_text((36, y), f'{i:>3}  {ln[:110]}', fontname='cour', fontsize=7.2); y += 11
    else:
        src = pymupdf.open(f)
        out.insert_pdf(src, from_page=s['page'] - 1, to_page=s['page'] - 1)
        page = out[-1]
    hits = 0
    for ph in s['find']:
        for q in page.search_for(ph):
            a = page.add_highlight_annot(q); a.set_colors(stroke=YEL); a.update(); hits += 1
    # header banner
    r = pymupdf.Rect(0, 0, page.rect.width, 62)
    page.draw_rect(r, color=None, fill=(0.06, 0.2, 0.4), overlay=True)
    src_lbl = s['file'] if s.get('model') else s['file'].split('/')[-1] + ('' if f.endswith('.txt') else f"  |  page {s['page']}")
    page.insert_textbox(pymupdf.Rect(12, 5, page.rect.width - 12, 40), s['claim'], fontsize=10, fontname='hebo', color=(1, 1, 1), overlay=True)
    page.insert_textbox(pymupdf.Rect(12, 38, page.rect.width - 12, 60), f"Source: {src_lbl}   ->   {s['verdict']}", fontsize=8, fontname='helv', color=(1, 0.85, 0.4), overlay=True)
    print(f"{s['claim'][:50]:52s} highlights={hits}")
out.save(sys.argv[2], garbage=3, deflate=True)
