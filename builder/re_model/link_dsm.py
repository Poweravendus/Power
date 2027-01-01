"""Point India_Power_Demand_Supply_Model.xlsx external link [4] at India_RE_Model.xlsx 'RE Model' (rows 24-29, 38; FY27E-FY34E = O-V).
Accepts formulas currently on '[4]RE Model' (old Power_Data_PPT layout) or '[4]Feed'. In-place XML patch of sheet5 formulas, the
link's sheet name, cached values and target. Usage: link_dsm.py <dsm.xlsx> <re_model_recalculated.xlsx>"""
import sys, re, zipfile, shutil, openpyxl
dsm, rem = sys.argv[1], sys.argv[2]
ROW = {'Feed': {6: 24, 7: 25, 8: 27, 9: 28, 10: 29, 13: 38}, 'RE Model': {38: 24, 39: 25, 40: 27, 41: 28, 42: 29, 77: 38}}
COL = dict(zip('GHIJKLMN', 'OPQRSTUV'))
src = openpyxl.load_workbook(rem, data_only=True)['RE Model']
zin = zipfile.ZipFile(dsm); tmp = dsm + '.tmp'; zo = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED); n = [0]
cur = zin.read('xl/externalLinks/externalLink4.xml').decode()
old = 'Feed' if 'sheetName val="Feed"' in cur else 'RE Model'
for it in zin.infolist():
    d = zin.read(it.filename)
    if it.filename == 'xl/worksheets/sheet5.xml':
        s = d.decode('utf-8')
        pat = r"'\[4\]" + re.escape(old) + r"'!([G-N])(\d+)\b"
        def rep(m):
            n[0] += 1; return f"'[4]RE Model'!{COL[m.group(1)]}{ROW[old][int(m.group(2))]}"
        s = re.sub(pat, rep, s); d = s.encode('utf-8')
    elif it.filename == 'xl/externalLinks/externalLink4.xml':
        rows = ''.join(f'<row r="{r}">' + ''.join(f'<cell r="{c}{r}"><v>{src[f"{c}{r}"].value}</v></cell>' for c in 'OPQRSTUV') + '</row>' for r in (24, 25, 27, 28, 29, 38))
        d = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><externalLink xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
             'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><externalBook r:id="rId1"><sheetNames><sheetName val="RE Model"/></sheetNames>'
             '<sheetDataSet><sheetData sheetId="0">' + rows + '</sheetData></sheetDataSet></externalBook></externalLink>').encode()
    elif it.filename == 'xl/externalLinks/_rels/externalLink4.xml.rels':
        d = d.decode().replace('Power_Data_PPT.xlsx', 'India_RE_Model.xlsx').encode()
    zo.writestr(it, d)
zo.close(); zin.close(); shutil.move(tmp, dsm); print('formulas repointed from', old, ':', n[0])
