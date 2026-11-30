"""OCR selected pages of a scanned PDF with Tesseract (layout-preserving), in parallel."""
import sys, os, subprocess, pymupdf
from concurrent.futures import ThreadPoolExecutor

pdf, outdir, dpi = sys.argv[1], sys.argv[2], int(sys.argv[3])
pages = range(int(sys.argv[4]), int(sys.argv[5]) + 1)
os.makedirs(outdir, exist_ok=True)
doc = pymupdf.open(pdf)


def job(p):
    png = os.path.join(outdir, f'p{p:03d}.png')
    txt = os.path.join(outdir, f'p{p:03d}')
    if os.path.exists(txt + '.txt'):
        return p
    pix = doc[p - 1].get_pixmap(dpi=dpi)
    pix.save(png)
    subprocess.run(['tesseract', png, txt, '--psm', '6', '-c', 'preserve_interword_spaces=1'], capture_output=True)
    return p


# render serially (pymupdf is not thread-safe), OCR in parallel
pngs = []
for p in pages:
    png = os.path.join(outdir, f'p{p:03d}.png')
    if not os.path.exists(png):
        doc[p - 1].get_pixmap(dpi=dpi).save(png)
    pngs.append(p)


def ocr(p):
    png = os.path.join(outdir, f'p{p:03d}.png')
    txt = os.path.join(outdir, f'p{p:03d}')
    if not os.path.exists(txt + '.txt'):
        subprocess.run(['tesseract', png, txt, '--psm', '6', '-c', 'preserve_interword_spaces=1'], capture_output=True)
    return p


with ThreadPoolExecutor(max_workers=4) as ex:
    for p in ex.map(ocr, pngs):
        pass
print('done', len(pngs))
