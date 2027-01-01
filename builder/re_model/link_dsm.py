"""Repoint India_Power_Demand_Supply_Model.xlsx external link [4] from Power_Data_PPT.xlsx 'RE Model' to India_RE_Model.xlsx 'Feed'.
In-place XML patch (no openpyxl round-trip): formulas in 'Under Construction Power Plants' rows 224-229 and 263 (G:N), the
external-link sheet name and cached values, and the link target. Usage: link_dsm.py <dsm.xlsx> <re_model_recalculated.xlsx>"""
import sys, re, zipfile, shutil, openpyxl
dsm, rem = sys.argv[1], sys.argv[2]
MAP = {38: 6, 39: 7, 40: 8, 41: 9, 42: 10, 77: 13}
fd = openpyxl.load_workbook(rem, data_only=True)['Feed']
zin = zipfile.ZipFile(dsm); tmp = dsm + '.tmp'; zout = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
n = 0
for it in zin.infolist():
    d = zin.read(it.filename)
    if it.filename == 'xl/worksheets/sheet5.xml':
        s = d.decode('utf-8')
        def rep(m):
            global n; n += 1
            return f"'[4]Feed'!{m.group(1)}{MAP[int(m.group(2))]}"
        s = re.sub(r"'\[4\]RE Model'!([G-N])(38|39|40|41|42|77)\b", rep, s)
        assert "[4]RE Model" not in s
        d = s.encode('utf-8')
    elif it.filename == 'xl/externalLinks/externalLink4.xml':
        rows = ''.join(f'<row r="{r}">' + ''.join(f'<cell r="{c}{r}"><v>{fd[f"{c}{r}"].value}</v></cell>' for c in 'GHIJKLMN') + '</row>' for r in (6, 7, 8, 9, 10, 13))
        d = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<externalLink xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
             '<externalBook r:id="rId1"><sheetNames><sheetName val="Feed"/></sheetNames><sheetDataSet><sheetData sheetId="0">' + rows +
             '</sheetData></sheetDataSet></externalBook></externalLink>').encode('utf-8')
    elif it.filename == 'xl/externalLinks/_rels/externalLink4.xml.rels':
        d = d.decode('utf-8').replace('Power_Data_PPT.xlsx', 'India_RE_Model.xlsx').encode('utf-8')
    zout.writestr(it, d)
zout.close(); zin.close(); shutil.move(tmp, dsm); print('formulas repointed:', n)
