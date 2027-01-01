"""Refresh the cached values of external links in <book.xlsx> from recalculated source workbooks (so LibreOffice recalcs use new
numbers). Usage: refresh_links.py <book.xlsx> <source_dir_with_recalculated_files>. Only the externalLink caches change."""
import sys, os, re, zipfile, shutil, urllib.parse, openpyxl
from lxml import etree
book, srcdir = sys.argv[1], sys.argv[2]
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
zin = zipfile.ZipFile(book); names = zin.namelist(); tmp = book + '.tmp'; zo = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
cache = {}
for it in zin.infolist():
    d = zin.read(it.filename)
    m = re.fullmatch(r'xl/externalLinks/externalLink(\d+)\.xml', it.filename)
    if m:
        rel = zin.read(f'xl/externalLinks/_rels/externalLink{m.group(1)}.xml.rels').decode()
        tgt = urllib.parse.unquote(re.search(r'Target="([^"]+)"', rel).group(1)).replace('\\', '/').split('/')[-1]
        src = os.path.join(srcdir, tgt)
        if os.path.exists(src):
            if src not in cache: cache[src] = openpyxl.load_workbook(src, data_only=True)
            wb = cache[src]; x = etree.fromstring(d)
            sn = [s.get('val') for s in x.findall('.//m:sheetName', NS)]
            n = 0
            for sd in x.findall('.//m:sheetData', NS):
                ws = wb[sn[int(sd.get('sheetId'))]] if sn[int(sd.get('sheetId'))] in wb.sheetnames else None
                if ws is None: continue
                for c in sd.findall('.//m:cell', NS):
                    v = ws[c.get('r')].value; ve = c.find('m:v', NS)
                    if v is None or isinstance(v, str):
                        continue
                    if ve is None: ve = etree.SubElement(c, '{%s}v' % NS['m'])
                    if c.get('t'): del c.attrib['t']
                    ve.text = repr(float(v)); n += 1
            d = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
            print(f'{tgt}: {n} cached cells refreshed')
    zo.writestr(it, d)
zo.close(); zin.close(); shutil.move(tmp, book)
