import openpyxl, datetime
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl
WB=openpyxl.load_workbook('/tmp/claude-0/s/825975579187/scratchpad/db/India_Power_Sector_DataBase.xlsx',data_only=True)
FYC=[gl(i) for i in range(ci('E'),ci('AC')+1)]; FYL=[f"FY{y:02d}" for y in range(2,27)]
MC=[gl(i) for i in range(ci('AK'),ci('HD')+1)]
def mlabel(col,ws): v=ws[f"{col}3"].value; return v.strftime('%b-%y') if isinstance(v,(datetime.date,datetime.datetime)) else str(v)
def row(sheet,r):
    ws=WB[sheet]
    lab=" ".join(str(ws.cell(r,c).value) for c in range(1,5) if ws.cell(r,c).value is not None)
    fy={l:ws[f"{c}{r}"].value for c,l in zip(FYC,FYL)}
    m={mlabel(c,ws):ws[f"{c}{r}"].value for c in MC}
    return lab,fy,m,ws[f"AH{r}"].value,ws[f"AI{r}"].value
