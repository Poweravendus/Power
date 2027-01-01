"""Move the demand-supply model's '[4]RE Model' references to the rows/columns in feed_rows.json (in-place XML patch, cache refreshed).
Usage: relink_rows.py <dsm.xlsx> <re_model_recalculated.xlsx> <old_rows_json>"""
import sys, re, json, zipfile, shutil, openpyxl
dsm, rem, oldj = sys.argv[1:4]
new = json.load(open('/home/user/Power/builder/re_model/feed_rows.json')); old = json.load(open(oldj))
keys = ('util', 'ci', 'roof_res', 'roof_ci', 'kusum', 'wind')
ROW = {old[k]: new[k] for k in keys}
fy = [f'FY{y}' for y in range(27, 35)]; COL = {old['cols'][f]: new['cols'][f] for f in fy}
src = openpyxl.load_workbook(rem, data_only=True)['RE Model']
zin = zipfile.ZipFile(dsm); tmp = dsm + '.tmp'; zo = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED); n = [0]
for it in zin.infolist():
    d = zin.read(it.filename)
    if it.filename == 'xl/worksheets/sheet5.xml':
        s = d.decode()
        def rep(m):
            n[0] += 1; return f"'[4]RE Model'!{COL[m.group(1)]}{ROW[int(m.group(2))]}"
        s = re.sub(r"'\[4\]RE Model'!([A-Z]+)(\d+)\b", rep, s); d = s.encode()
    elif it.filename == 'xl/externalLinks/externalLink4.xml':
        cols = [new['cols'][f] for f in fy]
        rows = ''.join(f'<row r="{new[k]}">' + ''.join(f'<cell r="{c}{new[k]}"><v>{src[f"{c}{new[k]}"].value}</v></cell>' for c in cols) + '</row>' for k in sorted(keys, key=lambda k: new[k]))
        d = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><externalLink xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
             'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><externalBook r:id="rId1"><sheetNames><sheetName val="RE Model"/></sheetNames>'
             '<sheetDataSet><sheetData sheetId="0">' + rows + '</sheetData></sheetDataSet></externalBook></externalLink>').encode()
    zo.writestr(it, d)
zo.close(); zin.close(); shutil.move(tmp, dsm); print('references moved:', n[0])
