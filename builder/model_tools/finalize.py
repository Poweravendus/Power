"""Final clean-up: author metadata, source lines, change-log sheets out of Power_Data_PPT, AI mentions removed."""
import sys, re, shutil, os
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/home/user/Power/builder/model_tools')
from lxml import etree
from xlsxpatch import Book
from split_db import remove_sheets
AUTHOR = 'Dheeraj Kripalani'
DC, CP = 'http://purl.org/dc/elements/1.1/', 'http://schemas.openxmlformats.org/package/2006/metadata/core-properties'

def author_xml(raw):
    x = etree.fromstring(raw)
    for ns, tag in ((DC, 'creator'), (CP, 'lastModifiedBy')):
        e = x.find(f'{{{ns}}}{tag}')
        if e is None: e = etree.SubElement(x, f'{{{ns}}}{tag}')
        e.text = AUTHOR
    return etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)

def zip_author(src, out):
    """Change only docProps/core.xml (and app.xml company/manager if present) by rewriting the zip."""
    import zipfile
    zi = zipfile.ZipFile(src); tmp = out + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            d = zi.read(it.filename)
            if it.filename == 'docProps/core.xml': d = author_xml(d)
            zo.writestr(it, d)
    os.replace(tmp, out)

PREFIX = {'S1_Consumption_Mix': 'Source: CEA General Review (via Captive sheet), BEE. ', 'S1_Industrial_Captive': 'Source: CEA General Review (via Captive sheet). ',
          'S2_Firm_vs_Evening': 'Source: CEA, Grid-India, PPAC. ', 'S3_Coal_PLF_Long': 'Source: CEA. ',
          'S3_Central_PLF': 'Source: CEA station-wise generation reports (Sub-Report 16). ', 'S3_Adani_Reconciliation': 'Source: CEA Broad Status of Thermal Power Projects, Adani Power filings. '}

def fix_ppt_file(src, out):
    b = Book(src)
    remove_sheets(b, ['S1_Change_Log', 'RE_Change_Log'])
    for sh, pre in PREFIX.items():
        c = b.get_cell(sh, 'B2')
        old = ''.join(c.itertext()) if c is not None else ''
        if not old.startswith('Source'):
            b.set_cell(sh, 'B2', string=pre + old, style=c.get('s') if c is not None else None)
    b.save(out); zip_author(out, out)

def fix_transmission(src, out):
    b = Book(src)
    ws = b.sheet('Change_Log')
    for c in ws.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}c'):
        t = ''.join(c.itertext())
        if 'Claude' in t:
            b.set_cell('Change_Log', c.get('r'), string=t.replace(' (Claude)', '').replace('Claude', ''), style=c.get('s'))
    b.save(out); zip_author(out, out)

if __name__ == '__main__':
    F = '/home/user/Power/final/'; os.makedirs(F, exist_ok=True)
    S = '/tmp/claude-0/s/825975579187/scratchpad/'
    fix_ppt_file(S + 'clean/Power_Data_PPT.xlsx', F + 'Power_Data_PPT.xlsx')
    fix_transmission('/home/user/Power/linked/Transmission_Master.xlsx', F + 'Transmission_Master.xlsx')
    for src, name in [(S + 'clean/India_Power_Sector_DataBase.xlsx', 'India_Power_Sector_DataBase.xlsx'),
                      (S + 'clean/India_Power_Demand_Supply_Model.xlsx', 'India_Power_Demand_Supply_Model.xlsx'),
                      (S + 'usermfg/SDS_dcr.xlsx', 'Solar_Demand_Supply.xlsx'),
                      ('/home/user/Power/linked/India_BESS_Database.xlsx', 'India_BESS_Database.xlsx'),
                      ('/home/user/Power/linked/CI_Database.xlsx', 'CI_Database.xlsx'),
                      (S + 'db/Renewable_All_Bids_Master.xlsx', 'Renewable_All_Bids_Master.xlsx'),
                      ('/home/user/Power/IEX_Market_Database.xlsx', 'IEX_Market_Database.xlsx'),
                      ('/home/user/Power/Cost_of_Firm_Power.xlsx', 'Cost_of_Firm_Power.xlsx')]:
        shutil.copy(src, F + name); os.chmod(F + name, 0o644); zip_author(F + name, F + name)
    print('done', sorted(os.listdir(F)))
