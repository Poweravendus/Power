"""Shared styles for the Vertis model (template: New Energy Infra Trust model)."""
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter as L, column_index_from_string as CI

GREY_LAB = PatternFill('solid', fgColor='FFD9D9D9')
GREY_DAT = PatternFill('solid', fgColor='FFF2F2F2')
KEY_FILL = PatternFill('solid', fgColor='FFDCE6F1')
CHK_FILL = PatternFill('solid', fgColor='FFFFFF00')
THIN = Side(style='thin', color='FF000000')
BLACK, BLUE, GREEN, RED = 'FF000000', 'FF0000FF', 'FF008000', 'FFFF0000'
NUM = '#,##0;\\(#,##0\\);"–"'
NUM1 = '#,##0.0;\\(#,##0.0\\);"–"'
NUM2 = '#,##0.00;\\(#,##0.00\\);"–"'
PCT = '0%;\\(0%\\);"–"'
PCT1 = '0.0%'
PCT2 = '0.00%'
DATE = 'd-mmm-yy'


def font(bold=False, color=BLACK, italic=False, size=9, name='Arial'):
    return Font(name=name, size=size, bold=bold, italic=italic, color=color)


def put(ws, ref, value, fmt=None, bold=False, color=None, fill=GREY_DAT, align='right', italic=False, border_b=False):
    c = ws[ref]
    c.value = value
    if color is None:
        if isinstance(value, str) and value.startswith('='):
            color = GREEN if ('!' in value and not any(op in value[1:] for op in '+-*/(') ) else BLACK
        elif isinstance(value, (int, float)):
            color = BLUE
        else:
            color = BLACK
    c.font = font(bold, color, italic)
    if fmt:
        c.number_format = fmt
    if fill is not None:
        c.fill = fill
    if align:
        c.alignment = Alignment(horizontal=align, vertical='center')
    if border_b:
        c.border = Border(bottom=THIN)
    return c


def label(ws, row, text, bold=False, note=None, border_b=False, fill=GREY_LAB, italic=False):
    c = ws.cell(row, 2, text)
    c.font = font(bold, BLACK, italic)
    if fill is not None:
        c.fill = fill
    if border_b:
        c.border = Border(bottom=THIN)
    if note:
        a = ws.cell(row, 1, note)
        a.font = font(False, RED, True, size=8)
        a.alignment = Alignment(horizontal='left')
    return c


def sheet_setup(ws, widths):
    ws.sheet_view.showGridLines = False
    ws.sheet_format.defaultRowHeight = 12
    for k, w in widths.items():
        ws.column_dimensions[k].width = w
